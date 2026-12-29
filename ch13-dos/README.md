# 13강 DoS와 DDoS

13강 "따라 해 보기"의 실행 순서다. 대기열 크기를 일부러 16으로 줄인 실습용 웹 서버에 SYN 100개를 보내, SYN 쿠키와 속도 제한의 효과를 비교한다. 보내는 개수와 대상은 `syn.sh`에 고정되어 있고, 네트워크는 `internal: true`라 VM 밖으로 나가지 않는다. **다른 서버를 대상으로 바꿔 쓰지 않는다. 허가 없이 다른 서버에 장애를 일으키면 정보통신망법 위반이다.**

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM, Docker와 Compose 설치됨) |
| 이미지 | ubuntu:24.04 + hping3, nftables. 1단계에서 만든다 |
| 네트워크 | `internal: true`라 VM 밖으로 나가지 않는다 |

| 이름 | 주소 | 역할 |
|---|---|---|
| web | 172.16.10.10 | 대기열이 작은 웹 서버 (처음에는 SYN 쿠키가 꺼져 있다) |
| client | 172.16.10.30 | 접속한 적이 있는 고객 |
| newcomer | 172.16.10.31 | 처음 오는 고객 |
| loader | 172.16.10.66 | SYN 100개를 보내고 응답을 무시하는 쪽 |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `compose.yaml` | 컨테이너 네 개. web의 대기열 크기와 SYN 쿠키 값을 여기서 정한다 |
| `box/` | 네 컨테이너가 함께 쓰는 이미지 |
| `syn.sh` | loader가 web에 SYN 100개를 보낸다. 개수와 대상이 고정되어 있다 |
| `scripts/web.py` | 실습용 웹 서버 |
| `scripts/visit.sh` | 다섯 번 접속해 성공한 횟수를 센다 |
| `scripts/queue.sh` | 반쯤 열린 연결의 수와 SYN 쿠키 상태를 본다 |
| `scripts/limit.nft` | 주소마다 새 연결의 수를 제한하는 규칙 |

## 실행 순서

### 1단계: 실습 서버 띄우기

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch13-dos ~/ch13 && cd ~/ch13
docker compose up -d --build
```

### 2단계: 공격 전 상태 확인

```bash
docker compose exec client /lab/visit.sh
docker compose exec web /lab/queue.sh
```

### 3단계: 대기열 채우기

```bash
./syn.sh
docker compose exec web /lab/queue.sh
docker compose exec web ss -tan state syn-recv | head -4
```

### 4단계: 고객에게 미친 영향

3단계 뒤에 바로 실행한다.

```bash
docker compose exec newcomer /lab/visit.sh
docker compose exec client /lab/visit.sh
```

리눅스는 SYN 쿠키가 꺼져 있을 때 대기열의 마지막 4분의 1을 접속한 적이 있는 상대에게 남겨 둔다. 그래서 client는 계속 접속되고, newcomer는 빈 칸이 생길 때까지 접속하지 못한다. newcomer도 한 번 접속한 뒤에는 접속한 적이 있는 상대로 취급된다. 성공 횟수는 할 때마다 조금씩 다르다.

### 5단계: 대기열이 비워지는 시간 확인

```bash
sleep 70; docker compose exec web /lab/queue.sh
docker compose exec newcomer /lab/visit.sh
```

### 6단계: SYN 쿠키 켜기

```bash
sed -i s/syncookies=0/syncookies=1/ compose.yaml && docker compose up -d web
./syn.sh
docker compose exec newcomer /lab/visit.sh
docker compose exec web /lab/queue.sh
```

### 7단계: 출발지 주소별 속도 제한

```bash
docker compose exec web nft -f /lab/limit.nft
./syn.sh
docker compose exec web nft list chain inet guard input
docker compose exec client /lab/visit.sh
```

### 8단계: 정리

```bash
docker compose down && cd ~ && rm -rf ~/ch13
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| 처음 온 고객도 5 / 5 | 3단계 뒤에 시간이 지남 | syn.sh 뒤에 바로 접속한다 |
| 4단계를 다시 하면 5 / 5 | newcomer도 접속한 적이 있게 됨 | web을 새로 띄운다 (--force-recreate) |
| 쿠키 Sent가 0 | syncookies가 0인 채로 있음 | compose.yaml을 확인한다 |
| `Pool overlaps with other one` | 다른 실습과 네트워크 대역이 겹침 | 그 실습 폴더에서 docker compose down |
