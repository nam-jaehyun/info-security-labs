# 12강 스캐닝·스푸핑·스니핑

12강 "따라 해 보기"의 실행 순서다. 격리된 네트워크에서 내 웹 서버를 스캔하고, ARP 스푸핑을 재현한 뒤 탐지하고 막는다. 네트워크는 `internal: true`라 VM 밖으로 나가지 않는다. **허가 없이 다른 네트워크나 시스템에 같은 일을 하면 정보통신망법 위반이 될 수 있다.**

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM, Docker와 Compose 설치됨) |
| 이미지 | ubuntu:24.04 + Nmap 7.94SVN. 1단계에서 만든다 |
| 네트워크 | `internal: true`라 VM 밖으로 나가지 않는다 |

| 이름 | 주소 | 역할 |
|---|---|---|
| web | 172.16.10.10 | 웹 서버. 80번은 열고 3306번은 방화벽으로 막았다 |
| client | 172.16.10.30 | 고객 PC |
| attacker | 172.16.10.66 | 스캔과 스푸핑을 하는 쪽 |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `scripts/web.nft` | 3306번을 버리고, 접속을 시도한 주소와 포트를 5분 동안 기록한다 |
| `scripts/scancheck.sh` | 한 주소가 접속을 시도한 포트의 수를 센다 |
| `scripts/arpcheck.sh` | MAC 주소 하나를 여러 IP가 함께 쓰는지 확인한다 |

## 실행 순서

### 1단계: 실습 네트워크와 호스트 찾기

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch12-scan-spoof ~/ch12 && cd ~/ch12
docker compose up -d --build
docker compose exec attacker nmap -sn 172.16.10.0/24
```

### 2단계: 스캔 방법 비교하기

```bash
docker compose exec attacker nmap -sS -p 22,80,3306 172.16.10.10
docker compose exec attacker nmap -sF -p 22,80,3306 172.16.10.10
```

### 3단계: 서비스와 버전 확인하기

```bash
docker compose exec attacker nmap -sV -p 80 172.16.10.10
```

### 4단계: 포트 스캔 탐지

```bash
docker compose exec client curl -s http://172.16.10.10/
docker compose exec web /lab/scancheck.sh
docker compose exec attacker nmap -F 172.16.10.10
docker compose exec web /lab/scancheck.sh
```

처음에 나오는 attacker의 포트 3개는 2단계에서 스캔한 것이다. 기록은 5분이 지나면 지워지므로, 2단계 뒤에 오래 쉬었다면 3개보다 적게 나온다.

### 5단계: 정상 상태의 ARP 테이블 확인

```bash
docker compose exec client ip neigh
docker compose exec client /lab/arpcheck.sh
```

### 6단계: ARP 스푸핑과 탐지

```bash
docker compose exec -d attacker arpspoof -i eth0 -t 172.16.10.30 -r 172.16.10.10
docker compose exec client ip neigh
docker compose exec client /lab/arpcheck.sh
```

### 7단계: attacker를 거치는 패킷 캡처

첫 번째 터미널에서 캡처를 시작하고, 20초 안에 두 번째 터미널에서 client로 접속한다.

```bash
# 첫 번째 터미널
docker compose exec attacker timeout 20 tcpdump -nqi eth0 -c 3 "tcp port 80 and src 172.16.10.30"
# 두 번째 터미널
cd ~/ch12 && docker compose exec client curl -s http://172.16.10.10/
```

같은 패킷이 두 번씩 나온다. attacker가 받을 때와 web으로 전달할 때 한 번씩 잡히기 때문이다. `tcp 0`은 TCP 데이터가 0바이트라는 뜻이다.

### 8단계: 정적 ARP로 막기

```bash
WEB=$(docker compose exec -T web cat /sys/class/net/eth0/address)
docker compose exec client ip neigh replace 172.16.10.10 lladdr $WEB dev eth0 nud permanent
docker compose exec client ip neigh show 172.16.10.10
docker compose exec client /lab/arpcheck.sh
docker compose exec attacker pkill arpspoof
```

### 9단계: 정리

```bash
docker compose down && cd ~ && rm -rf ~/ch12
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| ARP 테이블에 .66이 없음 | client에 저장된 적이 없거나 지워짐 | client에서 ping -c 1 172.16.10.66 |
| arpspoof 뒤에도 MAC이 그대로 | 아직 갱신되지 않음 | 3~4초 뒤 다시 본다 |
| scancheck가 처음부터 경고를 냄 | 앞의 스캔이 남아 있음 | 5분 뒤에 다시 세거나 새로 띄운다 |
| `Pool overlaps with other one` | 주소 대역이 같은 다른 실습의 네트워크가 남아 있음 (컨테이너를 멈추기만 해도 남는다) | 그 실습 폴더에서 docker compose down |
