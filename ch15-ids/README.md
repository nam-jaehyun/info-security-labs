# 15강 침입 탐지와 차단

15강 "따라 해 보기"의 실행 순서다. 웹 서버 옆에 Snort 3 센서를 두고, 규칙 하나를 고쳐 가며 오탐과 미탐을 줄인다. 요청은 모두 `internal: true` 네트워크 안의 실습용 웹 서버(172.16.10.10)로만 간다.

센서 이미지로 검증한 이미지는 Snort 3.10.0.0, `sha256:f15f714fd61ade114b1039687dd43352cae26cd6401b89f2b03404e0d21e322f`다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM, Docker와 Compose 설치됨) |
| 이미지 | ciscotalos/snort3 (내려받는 크기 약 500MB, 디스크 약 1.8GB), python:3.12-slim. 실습 전에 `docker compose pull`로 받아 둔다 |
| 네트워크 | `internal: true`라 VM 밖으로 나가지 않는다 |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `ids.sh` | 규칙을 넣어 센서를 켜고, 요청을 보낸 뒤 경보를 보여 준다 |
| `replay.sh` | 저장해 둔 패킷을 차단 모드로 다시 검사한다 |
| `rules/` | 1 넓은 규칙, 2 고친 규칙, 3 횟수 규칙, 4 차단 규칙 |
| `samples/web.pcap` | 실습 네트워크에서 저장한 패킷 37개 (정상 요청과 /admin/login) |
| `app/` | 실습용 웹 서버(web.py)와 요청 보내기(visit.py) |

## 실행 순서

### 1단계: 센서 띄우기

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch15-ids ~/ch15 && cd ~/ch15
docker compose up -d
docker compose exec sensor snort -V
```

### 2단계: 첫 규칙 읽고 검사하기

```bash
grep -v '^#' rules/1-wide.rules
docker compose exec sensor bash -c 'snort -c $CONF -R rules/1-wide.rules -T' | tail -2
```

### 3단계: 정탐과 오탐 확인하기

```bash
./ids.sh 1-wide.rules /admin/login
./ids.sh 1-wide.rules normal
```

경보가 나오지 않으면 `docker compose ps`로 sensor가 떠 있는지 먼저 확인한다.

### 4단계: 미탐 확인하기

```bash
./ids.sh 1-wide.rules /ADMIN/login
```

### 5단계: 규칙을 고쳐 오탐과 미탐 줄이기

```bash
./ids.sh 2-uri.rules normal
./ids.sh 2-uri.rules /admin/login /ADMIN/login
```

### 6단계: 횟수 조건으로 비밀번호 대입 탐지하기

```bash
./ids.sh 3-login.rules login 3
./ids.sh 3-login.rules login 8
```

### 7단계: 경보 규칙과 차단 규칙의 판정 비교하기

```bash
./replay.sh 4-block.rules web.pcap
./replay.sh 2-uri.rules web.pcap
```

### 8단계: 정리

```bash
docker compose down && cd ~ && rm -rf ~/ch15
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| 경보가 하나도 없음 | 체크섬이 틀린 패킷을 버림 | -k none을 붙인다 (ids.sh에 들어 있다) |
| `service "sensor" is not running` | 컨테이너가 뜨지 않음 | `docker compose up -d` |
| `센서가 시작하지 못했다` | 규칙 문법 오류 | 함께 나온 ERROR 줄에서 파일 이름과 줄 번호를 확인해 고친다. 2단계의 문법 검사(snort -T)에서도 같은 줄이 나온다 |
| 이미지를 받는 데 오래 걸림 | 센서 이미지가 크다 | 실습 전에 docker compose pull |
