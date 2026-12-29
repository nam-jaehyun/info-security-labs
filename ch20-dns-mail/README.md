# 20강 DNS·메일·FTP 보안

20강 "따라 해 보기"의 실행 순서다. 하늘마켓의 DNS 서버를 고치며 영역 전송을 막고, SPF·DKIM·DMARC로 메일 세 통을 확인하고, DNSSEC 서명을 검증한다. 네트워크는 `internal: true`라 VM 밖으로 나가지 않는다. 다른 곳의 DNS에 영역 전송을 시도하지 않는다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM, Docker와 Compose 설치됨) |
| 이미지 | ubuntu:24.04 + BIND 9.18.39, python3-dkim, python3-spf. 1단계에서 만든다 |
| 네트워크 | `internal: true`라 VM 밖으로 나가지 않는다 |

| 이름 | 주소 | 역할 |
|---|---|---|
| ns1 | 172.16.10.53 | 주 DNS 서버 (market.example.com) |
| ns2 | 172.16.10.54 | 보조 DNS 서버 |
| client | 172.16.10.30 | 외부에서 질의하는 PC, 메일을 받는 서버 |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `conf/primary-open.conf`, `-safe`, `-dnssec` | 고치기 전, 고친 뒤, 서명까지 한 설정. `use.sh`로 바꾼다 |
| `zones/market.zone` | 영역 파일 |
| `addkey.sh`, `tools/dkimkey.sh` | DKIM 키를 만들고 공개 키를 DNS에 올린다. 키가 이미 있으면 그대로 쓴다 |
| `tools/mail.py`, `check.sh` | 메일 서명과 SPF·DKIM·DMARC 확인 (개념 확인용 단순 구현) |
| `tools/validate.sh` | 받아 둔 공개 키(Trust Anchor)로 DNSSEC 서명 검증 |

## 실행 순서

### 1단계: DNS 서버 띄우기

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch20-dns-mail ~/ch20 && cd ~/ch20
docker compose up -d --build
docker compose exec client dig +short @172.16.10.53 www.market.example.com
```

### 2단계: 영역 전송 시도하기

```bash
docker compose exec client dig @172.16.10.53 market.example.com AXFR +noall +answer | awk '$4=="A"'
```

### 3단계: 영역 전송 막기

```bash
./use.sh safe
docker compose exec client dig @172.16.10.53 market.example.com AXFR +noall +answer
docker compose exec ns2 dig @172.16.10.53 market.example.com AXFR +noall +answer | wc -l
docker compose logs ns1 | grep -o "172.*denied" | tail -1
```

### 4단계: 재귀 질의와 버전 확인하기

```bash
docker compose exec client dig @172.16.10.53 www.example.org | grep -E 'status|WARN'
docker compose exec client dig +short @172.16.10.53 version.bind CH TXT
```

### 5단계: 메일 레코드 올리고 조회하기

```bash
./addkey.sh
docker compose exec client dig +short @172.16.10.53 TXT market.example.com
docker compose exec client dig +short @172.16.10.53 TXT _dmarc.market.example.com
docker compose exec client dig +short @172.16.10.53 TXT mail2027._domainkey.market.example.com
```

### 6단계: 정상 메일 서명하고 확인하기

```bash
docker compose exec -T client python3 /tools/mail.py sign - /tools/notice.eml > signed.eml
docker compose cp signed.eml client:/tmp/
docker compose exec client python3 /tools/mail.py check 203.0.113.25 /tmp/signed.eml
```

### 7단계: 위조 메일과 변조된 메일 확인하기

```bash
./check.sh notice
./check.sh signed
./check.sh changed
```

### 8단계: DNSSEC 서명 검증하기

```bash
./use.sh dnssec
docker compose exec client /tools/validate.sh www.market.example.com
./use.sh safe
docker compose exec client /tools/validate.sh www.market.example.com | tail -1
```

### 9단계: 정리

```bash
docker compose down -v && cd ~ && rm -rf ~/ch20
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| `connection refused, timed out` | ns1이 아직 뜨지 않음 | 3초 뒤 다시 질의한다 |
| `No such file or directory: '/tmp/signed.eml'` | client를 새로 띄워 파일이 없어짐 | 6단계부터 다시 한다 |
| `Pool overlaps with other one` | 서브넷이 겹치는 다른 실습이 떠 있음 | 그 폴더에서 `docker compose down`을 실행한다 |
