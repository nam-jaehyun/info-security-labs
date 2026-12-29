# 16강 VPN과 보안 프로토콜

16강 "따라 해 보기"의 실행 순서다. 재택 직원의 노트북과 회사 게이트웨이 사이에 WireGuard 터널을 만들고, 터널 안팎에서 같은 요청을 비교한다. 이어서 TLS 1.3과 1.2의 핸드셰이크를 패킷으로 본다. 두 네트워크 모두 `internal: true`라 트래픽이 VM 밖으로 나가지 않는다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM, Docker와 Compose 설치됨) |
| 이미지 | ubuntu:24.04 + wireguard-tools, TShark 4.2.2. 1단계에서 만든다 |
| 네트워크 | `internal: true`라 VM 밖으로 나가지 않는다 |

| 이름 | 주소 | 역할 |
|---|---|---|
| laptop | 203.0.113.50, 터널 10.9.0.2 | 집에 있는 직원의 노트북 |
| gw | 203.0.113.254, 172.16.20.254, 터널 10.9.0.1 | VPN 게이트웨이 |
| web | 203.0.113.10 | 공개 웹 서버 (HTTPS) |
| office | 172.16.20.20 | 사내 업무 서버 (HTTP) |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `scripts/setup.sh` | wg0.conf를 만들고 터널을 올린다 |
| `scripts/web.sh`, `scripts/office.sh` | 웹 서버와 업무 서버 |
| `watch.sh` | 게이트웨이의 외부 인터페이스(ext)나 터널 인터페이스(wg0)에서 패킷을 본다 |
| `tls.sh` | TLS 버전을 정해 접속하고 핸드셰이크를 보여 준다 |

## 실행 순서

### 1단계: 실습 네트워크 띄우기

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch16-vpn ~/ch16 && cd ~/ch16
docker compose up -d --build
```

### 2단계: 터널 없이 접속해 보기

```bash
docker compose exec laptop curl -s -m 3 http://172.16.20.20/orders.txt; echo "exit $?"
docker compose exec laptop ip route
```

### 3단계: 키 쌍 만들기

```bash
docker compose exec laptop bash -c 'cd /etc/wireguard && umask 077 && wg genkey | tee key | wg pubkey > pub; cat pub'
docker compose exec gw bash -c 'cd /etc/wireguard && umask 077 && wg genkey | tee key | wg pubkey > pub; cat pub'
LAPTOP=$(docker compose exec -T laptop cat /etc/wireguard/pub)
GW=$(docker compose exec -T gw cat /etc/wireguard/pub)
```

`$LAPTOP`과 `$GW`는 지금 연 셸에만 남는다. 셸을 새로 열면 두 줄을 다시 실행한다.

### 4단계: WireGuard 터널 설정과 접속

```bash
docker compose exec gw /lab/setup.sh 10.9.0.1/24 "$LAPTOP" 10.9.0.2/32
docker compose exec laptop /lab/setup.sh 10.9.0.2/24 "$GW" 10.9.0.0/24,172.16.20.0/24 203.0.113.254:51820
docker compose exec laptop curl -s http://172.16.20.20/orders.txt
```

### 5단계: 터널의 상태와 경로 확인

```bash
docker compose exec laptop wg show
docker compose exec laptop ip route get 172.16.20.20
docker compose exec laptop ip route get 203.0.113.10
```

### 6단계: 터널 안팎의 패킷 비교

```bash
./watch.sh ext
./watch.sh wg0
```

### 7단계: 허용 주소 변경과 피어 삭제

```bash
docker compose exec gw wg set wg0 peer "$LAPTOP" allowed-ips 10.9.0.3/32
docker compose exec laptop curl -s -m 3 http://172.16.20.20/orders.txt; echo "exit $?"    # 28
docker compose exec gw wg set wg0 peer "$LAPTOP" allowed-ips 10.9.0.2/32
docker compose exec laptop curl -s -m 3 http://172.16.20.20/orders.txt
docker compose exec gw wg set wg0 peer "$LAPTOP" remove
docker compose exec laptop curl -s -m 3 http://172.16.20.20/orders.txt; echo "exit $?"    # 28
```

### 8단계: TLS 1.3 핸드셰이크 관찰

실습용 자체 서명 인증서라 `tls.sh`는 `curl -k`로 인증서 검증을 생략한다. 실제 서비스에서는 쓰지 않는다.

```bash
./tls.sh 1.3
```

### 9단계: TLS 1.2 핸드셰이크와 비교

```bash
./tls.sh 1.2
```

### 10단계: 정리

```bash
docker compose down && cd ~ && rm -rf ~/ch16
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| latest handshake 줄이 없음 | 공개 키를 바꿔 넣었거나 주소가 틀림 | 접속을 시도하고 $GW, $LAPTOP을 확인한다 |
| 핸드셰이크 뒤에도 접속되지 않음 | AllowedIPs에 주소가 빠짐 | 양쪽 allowed ips를 확인한다 |
| `Unable to access interface` | wg0이 올라가지 않음 | 4단계의 setup.sh를 다시 실행한다 |
| tls.sh가 빈 결과를 냄 | 패킷 저장이 늦게 시작됨 | 한 번 더 실행한다 |
