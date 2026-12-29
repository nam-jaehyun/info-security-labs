# 14강 방화벽

14강 "따라 해 보기"의 실행 순서다. 외부, DMZ, 내부망을 컨테이너로 만들고, 방화벽(fw)의 nftables 규칙을 하나씩 더하며 같은 접속 일곱 가지의 결과를 비교한다. 세 네트워크 모두 `internal: true`라 VM 밖으로 나가지 않는다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM, Docker와 Compose 설치됨) |
| 이미지 | ubuntu:24.04 + nftables 1.0.9, conntrack. 1단계에서 만든다 |
| 네트워크 | `internal: true`라 VM 밖으로 나가지 않는다 |

| 이름 | 주소 | 역할 |
|---|---|---|
| outside | 203.0.113.50 | 외부 사용자이자 외부 서버 |
| fw | 203.0.113.254, 172.16.10.254, 172.16.20.254 | 방화벽 |
| web | 172.16.10.10 | DMZ의 웹 서버 (80, 22) |
| db | 172.16.20.20 | 내부망의 회원 DB (3306, 22) |
| pc | 172.16.20.30 | 내부망의 직원 PC (22) |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `matrix.sh` | 일곱 가지 접속을 시험해 허용과 차단을 출력한다 |
| `rules/1-base.nft` | 기본 차단. 이미 맺은 연결(established)과 관련 통신(related)만 허용 |
| `rules/2-dmz.nft` | 외부 → 웹, 웹 → DB, 내부 → 웹, 내부 → 외부만 허용 |
| `rules/3-nat.nft` | masquerade와 DNAT |
| `rules/bad-order.nft` | 순서가 잘못된 규칙의 예 |
| `box/` | 다섯 컨테이너가 함께 쓰는 이미지. 서비스는 접속한 주소만 알려 주는 작은 서버다 |

## 실행 순서

### 1단계: 네트워크와 컨테이너 준비

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch14-firewall ~/ch14 && cd ~/ch14
docker compose up -d --build
docker compose exec fw ip -br -4 addr
```

### 2단계: 규칙이 없을 때

```bash
./matrix.sh
```

### 3단계: 기본 정책을 차단으로 바꾸기

```bash
docker compose exec fw nft -f /rules/1-base.nft
docker compose exec fw nft list ruleset
./matrix.sh
```

### 4단계: DMZ 정책 적용하기

```bash
docker compose exec fw nft -f /rules/2-dmz.nft
./matrix.sh
```

### 5단계: 카운터로 확인하기

```bash
docker compose exec fw nft list chain inet fw forward
```

### 6단계: NAT로 주소 바꾸기

```bash
docker compose exec pc python3 /try.py 203.0.113.50 80
docker compose exec fw nft -f /rules/3-nat.nft
docker compose exec pc python3 /try.py 203.0.113.50 80
docker compose exec outside python3 /try.py 203.0.113.254 80
docker compose exec fw conntrack -L -p tcp
```

### 7단계: 순서가 잘못된 규칙 확인하기

```bash
docker compose exec fw nft -f /rules/bad-order.nft
docker compose exec web python3 /try.py 172.16.20.30 22     # 연결된다
docker compose exec fw nft -c -f /rules/2-dmz.nft && echo syntax ok
docker compose exec fw nft -f /rules/2-dmz.nft
docker compose exec web python3 /try.py 172.16.20.30 22     # 막힌다
```

### 8단계: drop과 reject 비교하기

```bash
docker compose exec fw nft insert rule inet fw forward \
      ip saddr 203.0.113.0/24 ip daddr 172.16.20.0/24 meta l4proto tcp \
      ct state new reject with tcp reset
docker compose exec outside python3 /try.py 172.16.20.20 3306   # 바로 거부된다
docker compose exec pc python3 /try.py 203.0.113.50 80          # 내부 PC의 접속은 그대로 된다
```

`ct state new`를 빼면 내부 PC가 먼저 시작한 접속의 응답까지 거부해, 내부 PC에서 외부로 접속할 수 없다.

### 9단계: 정리

```bash
docker compose down && cd ~ && rm -rf ~/ch14
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| 모든 접속이 응답 없음 | 기본 차단만 적용된 상태 | 2-dmz.nft를 적용한다 |
| `service "fw" is not running` | 컨테이너가 실행되지 않음 | `docker compose up -d --build` |
| `syntax error, unexpected …` | 규칙 파일의 오타 | nft -c -f로 먼저 검사 |
| NAT가 사라짐 | flush ruleset이 모두 지움 | 3-nat.nft를 다시 적용한다 |
