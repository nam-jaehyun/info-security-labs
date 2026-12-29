# 1강 실습 환경 준비와 점검

1강 "따라 해 보기"의 실행 순서다. 이 과목의 실습을 모두 실행할 Ubuntu 24.04 VM 한 대(sec-1)를 확인하고, 외부와 끊긴 실습 네트워크에 컨테이너 세 개를 띄운다. 그 안에서 HTTP 평문 로그인이 패킷에 그대로 보이는 것(기밀성)과, 해시로 파일 변조를 탐지하는 것(무결성)을 확인한다.

## 필요한 서버

| Host | 주소 | 사양 |
|---|---|---|
| sec-1 | 10.0.1.10 | Ubuntu 24.04 LTS, 4 vCPU, 메모리 8GiB, 디스크 60GiB, NIC 하나, 인터넷 연결 |

기준 버전: Ubuntu 24.04.3 LTS(Kernel 6.8.0-71-generic), Docker 29.1.3(`docker.io`), Docker Compose 2.40.3(`docker-compose-v2`), git 2.43.0.

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `compose.yaml` | 컨테이너 세 개(web, client, attacker)와 외부와 끊긴 실습 네트워크 `lab`(172.16.10.0/24, bridge 이름 `br-lab`, `internal: true`) |
| `web/app.py` | 하늘마켓 관리자 로그인(`POST /login`, HTTP 평문)과 쿠폰 파일(`/files/`)을 내주는 실습용 웹 서버. 실습 네트워크 밖에서 쓰지 않는다 |
| `web/files/coupon.txt`, `coupon.txt.sha256` | 쿠폰 파일과 그 SHA-256 해시 |
| `attacker/Dockerfile` | curl, ping이 든 Ubuntu 24.04 이미지. client와 attacker가 함께 쓴다 |

## 실행 순서

명령은 모두 sec-1에서 일반 사용자(student)로 실행한다.

### 1단계: 실습 VM 확인

```bash
lsb_release -d
nproc
free -h
df -h /
```

`Gi`와 `G`는 1,024 단위다. 메모리 8GiB(8,192MB)를 할당하면 `7.8Gi`, 디스크 60GiB를 할당하면 `58G` 정도로 보인다. 커널과 부팅 영역이 쓰는 만큼 작다.

### 2단계: Docker와 Compose 설치

```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2 git tcpdump
sudo usermod -aG docker $USER
# 로그아웃한 뒤 다시 로그인한다
docker version --format '{{.Server.Version}}'
docker compose version
id -nG          # docker가 보여야 한다
```

docker 그룹은 root와 같은 권한을 주므로 실습 VM에서만 쓴다.

### 3단계: 실습 파일 받기

```bash
cd ~
git clone https://github.com/nam-jaehyun/info-security-labs
cp -r info-security-labs/ch01-lab-setup ~/ch01
cd ~/ch01 && ls       # README.md  attacker  compose.yaml  web
```

### 4단계: 실습 네트워크 띄우기

```bash
docker compose up -d --build
docker compose ps --format 'table {{.Name}}\t{{.Status}}'
ip -br addr show br-lab        # 172.16.10.1/24
```

`buildx isn't installed` 경고가 나와도 이미지는 그대로 만들어진다.

### 5단계: 격리 확인

```bash
docker compose exec client curl -s http://172.16.10.10/              # 로그인 화면 HTML
docker compose exec attacker ping -c 2 172.16.10.10                   # 0% packet loss
docker compose exec attacker curl -m 5 -sS https://example.com        # Could not resolve host
docker compose exec attacker ping -c 1 -W 2 198.51.100.7              # Network is unreachable
```

첫 명령의 출력이 비어 있으면 웹 서버가 아직 준비되지 않은 것이다. 몇 초 뒤 다시 실행한다.

### 6단계: HTTP 평문 로그인 패킷 캡처 (기밀성)

터미널 두 개를 연다.

```bash
# 터미널 1
sudo tcpdump -l -i br-lab -A -n "tcp port 80" | grep -a "pw="
# 터미널 2
docker compose exec client curl -s \
    -d "id=admin&pw=spring2026!" http://172.16.10.10/login
```

터미널 1에 `id=admin&pw=spring2026!`이 찍힌다. Ctrl+C로 끝낸다.

### 7단계: 해시로 쿠폰 변조 탐지 (무결성)

```bash
docker compose exec client curl -s \
    -O http://172.16.10.10/files/coupon.txt -O http://172.16.10.10/files/coupon.txt.sha256
docker compose exec client sha256sum -c coupon.txt.sha256             # coupon.txt: OK
docker compose exec web sed -i 's/3,000원/30,000원/' files/coupon.txt   # 서버의 쿠폰 금액을 바꾼다
docker compose exec client curl -s -O http://172.16.10.10/files/coupon.txt
docker compose exec client cat coupon.txt                             # 30,000원 할인
docker compose exec client sha256sum -c coupon.txt.sha256             # coupon.txt: FAILED
```

### 8단계: 정리

```bash
docker compose down
ip link show br-lab        # Device "br-lab" does not exist.
```

이미지는 남겨 둔다. 다시 하려면 `docker compose up -d`만 실행한다. 컨테이너를 새로 만들므로 쿠폰 파일도 처음 내용(3,000원)으로 돌아온다.

## 자주 만나는 오류

| 메시지 | 원인 | 해결 |
|---|---|---|
| `permission denied while trying to connect to the docker API` | docker 그룹이 현재 세션에 아직 없음 | 로그아웃 후 다시 로그인 |
| `no configuration file provided: not found` | `compose.yaml`이 없는 폴더에서 실행 | `cd ~/ch01` 뒤 다시 실행 |
| `tcpdump: br-lab: No such device exists` | 실습 네트워크를 띄우지 않음 | `docker compose up -d` |
| `curl: (6) Could not resolve host` (attacker에서) | 실습 네트워크는 외부와 끊겨 있다 | 정상이다. 격리가 제대로 된 결과 |
