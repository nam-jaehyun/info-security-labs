# 19강 세션과 웹 서버 보안

19강 "따라 해 보기"의 실행 순서다. 같은 쇼핑몰을 고치기 전(old)과 고친 뒤(new)로 띄워 놓고 같은 요청의 결과를 비교한다. 네트워크는 `internal: true`라 VM 밖으로 나가지 않는다. 허가 없이 다른 사람의 사이트에 같은 시도를 하면 정보통신망법 위반이 될 수 있다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM, Docker와 Compose 설치됨) |
| 이미지 | ubuntu:24.04 + nginx 1.24.0, Python. 1단계에서 만든다 |
| 네트워크 | `internal: true`라 VM 밖으로 나가지 않는다 |

| 이름 | 주소 | 역할 |
|---|---|---|
| old.example.com | 172.16.10.11 | 고치기 전 사이트 |
| new.example.com | 172.16.10.10 | 고친 사이트 |
| client | 172.16.10.30 | 접속용 컨테이너 |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `app/shop.py` | 세션을 다루는 작은 쇼핑몰. old와 new의 동작이 다르다 |
| `conf/old.conf`, `conf/new.conf` | nginx 설정 |
| `web.sh`, `jar.sh` | client에서 curl 실행, 저장된 세션 ID 보기 |
| `tries.sh` | 틀린 비밀번호로 열 번 로그인하기 |
| `tools/headers.py` | 두 사이트의 보안 헤더와 쿠키 속성 비교 |
| `site/` | 공개되는 파일. 디렉터리 목록, `.env`, 인증서 발급용 경로를 확인하는 데 쓴다 |

## 실행 순서

### 1단계: 두 사이트 띄우기

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch19-session ~/ch19 && cd ~/ch19
docker compose up -d --build
./web.sh -i http://old.example.com/
docker compose exec client rm -f /tmp/jar
```

### 2단계: 세션 ID 살펴보기

```bash
for i in 1 2 3; do docker compose exec -T client curl -s -D - -o /dev/null http://old.example.com/ | grep Set; done
for i in 1 2 3; do docker compose exec -T client curl -sk -D - -o /dev/null https://new.example.com/ | grep Set | cut -c13-; done
```

### 3단계: 로그인 전후의 세션 ID 비교하기

```bash
./web.sh https://old.example.com/ > /dev/null; ./jar.sh old
./web.sh -d "id=1001&pw=spring" https://old.example.com/login; ./jar.sh old
./web.sh https://new.example.com/ > /dev/null; ./jar.sh new
./web.sh -d "id=1001&pw=spring" https://new.example.com/login; ./jar.sh new
```

### 4단계: HTTP로 접속해 Secure 속성 확인하기

```bash
./web.sh -v http://old.example.com/ 2>&1 | grep -iE '> cookie|< HTTP|< Loc'
./web.sh -v http://new.example.com/ 2>&1 | grep -iE '> cookie|< HTTP|< Loc'
```

### 5단계: 로그아웃한 뒤 복사한 쿠키 쓰기

```bash
docker compose exec client cp /tmp/jar /tmp/copy
./web.sh -X POST https://old.example.com/logout
docker compose exec client curl -sk -b /tmp/copy https://old.example.com/
./web.sh -d "id=1001&pw=spring" https://new.example.com/login
docker compose exec client cp /tmp/jar /tmp/copy
./web.sh -X POST https://new.example.com/logout
docker compose exec client curl -sk -b /tmp/copy https://new.example.com/
```

### 6단계: 유휴 시간 확인하기

유휴 시간은 실습용으로 20초로 줄였다.

```bash
./web.sh -d "id=1001&pw=spring" https://new.example.com/login
./web.sh https://new.example.com/
sleep 21; ./web.sh https://new.example.com/
```

### 7단계: 헤더와 쿠키 점검하기

```bash
docker compose exec client python3 /tools/headers.py old new
```

### 8단계: 노출된 파일 확인하기

```bash
./web.sh http://old.example.com/files/ | grep -o '>[a-z-]*.txt'
./web.sh http://old.example.com/.env
for p in files/ .env .well-known/acme-challenge/token files/sale.txt; do ./web.sh -o /dev/null -w "%{http_code} $p\n" https://new.example.com/$p; done
```

`site/.env`와 `token`의 값은 실습용으로 지어낸 것이다. 인증서 자동 발급(ACME)에 쓰는 경로는 `new.conf`에서 따로 허용해 200이 나온다.

### 9단계: 로그인 횟수 제한

`burst=5 nodelay`는 기준을 넘은 요청을 5번까지 기다리지 않고 바로 처리한다는 뜻이다.

```bash
grep 'limit_req ' conf/new.conf
./tries.sh old
./tries.sh new
```

### 10단계: 정리

```bash
docker compose down && cd ~ && rm -rf ~/ch19
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| 로그인했는데 곧 guest가 됨 | 유휴 시간 20초가 지남 | 다시 로그인한 뒤 바로 요청한다 |
| `502 Bad Gateway` | 앱이 아직 뜨지 않음 | 2~3초 뒤 다시 요청한다 |
| 처음부터 429가 나옴 | 앞의 시도가 아직 횟수에 포함됨 | 15초 기다린다 |
| 세션 ID가 슬라이드와 다름 | 새 세션을 만들 때마다 달라진다 | 정상이다 |
