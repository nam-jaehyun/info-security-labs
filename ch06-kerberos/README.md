# 6강 키 분배와 인증 프로토콜

6강 "따라 해 보기"의 실행 순서다. 실습 VM 안에 Kerberos 컨테이너 세 개(KDC, 직원 PC, 주문 관리 서버)를 띄우고, 사용자와 서비스를 등록한 뒤 TGT와 서비스 티켓을 받는다. KDC 로그와 클라이언트 추적 기록으로 AS_REQ, TGS_REQ, 사전 인증 과정을 확인한다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM, Docker와 Compose 설치됨) |
| 이미지 | ubuntu:24.04 + MIT Kerberos 1.20 (krb5-kdc, krb5-admin-server, krb5-user). 1단계에서 만든다 |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `compose.yaml` | kdc(172.16.10.88), client(172.16.10.30), web(172.16.10.10). `internal: true` 네트워크라 VM 밖으로 나가지 않는다 |
| `krb/Dockerfile` | 세 컨테이너가 함께 쓰는 이미지 |
| `krb/krb5.conf` | 영역 이름 MARKET.EXAMPLE.COM, KDC 주소 |
| `krb/kdc.conf` | 계정 DB 위치, 암호화 방식(AES), 티켓 최대 수명 10시간, 모든 Principal에 사전 인증 요구(`+preauth`), 로그 파일 |
| `kdclog.py` | KDC 로그(/var/log/krb5kdc.log)를 시각, 메시지 종류, 결과, 요청자 → 서비스만 남겨 보여 준다 |

실습용 비밀번호는 사용자 order1이 `Spring2027`, KDC 마스터 키가 `kdc-master-2027`이다.

## 실행 순서

2단계부터는 `~/ch06`에서 실행한다.

### 1단계: 준비

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch06-kerberos ~/ch06 && cd ~/ch06
docker compose up -d --build
```

### 2단계: KDC 구성과 Principal 등록

```bash
docker compose exec kdc kdb5_util create -s -P kdc-master-2027
docker compose exec kdc kadmin.local -q 'addprinc -pw Spring2027 order1'
docker compose exec kdc kadmin.local -q 'addprinc -randkey HTTP/web.market.example.com'
docker compose exec kdc krb5kdc
```

### 3단계: TGT 받기 (비밀번호 Spring2027)

```bash
docker compose exec client kinit order1
docker compose exec client klist
```

### 4단계: 서비스 티켓 받기

```bash
docker compose exec client kvno HTTP/web.market.example.com
docker compose exec client klist
```

### 5단계: KDC 로그에서 요청 순서 확인

```bash
python3 kdclog.py
```

### 6단계: KRB5_TRACE로 사전 인증 과정 확인

kinit의 추적 기록을 컨테이너 안의 파일에 남긴 뒤 필요한 줄만 본다. kinit의 출력을 바로 파이프로 넘기면 입력한 비밀번호가 화면에 그대로 보이므로 두 명령으로 나눈다.

```bash
docker compose exec -e KRB5_TRACE=/tmp/trace.log client kinit order1
docker compose exec client cat /tmp/trace.log | sed 's/^.*[0-9]: //' \
      | grep -E 'error|etype info|for next|AS key' | cut -c1-80
```

### 7단계: 틀린 비밀번호와 PREAUTH_FAILED 로그 (wrong-pass 입력)

```bash
docker compose exec kdc kadmin.local -q 'getprinc order1' | grep Attributes
docker compose exec client kinit order1
python3 kdclog.py 2
```

### 8단계: 서비스 키를 keytab에 저장

```bash
docker compose exec kdc kadmin.local -q 'ktadd -k /tmp/http.keytab HTTP/web.market.example.com'
docker compose --progress quiet cp kdc:/tmp/http.keytab .
docker compose --progress quiet cp http.keytab web:/etc/krb5.keytab
docker compose exec web klist -k
docker compose exec web kinit -k HTTP/web.market.example.com
docker compose exec web kvno -k /etc/krb5.keytab HTTP/web.market.example.com
```

`kinit -k`는 비밀번호 대신 keytab의 키로 TGT를 받는다. `kvno -k`는 받은 서비스 티켓을 keytab의 키로 복호화해 보고, 맞으면 `keytab entry valid`를 출력한다.

### 9단계: 티켓 수명과 삭제

```bash
docker compose exec client kinit -l 2m order1
docker compose exec client klist
docker compose exec client kdestroy
```

### 10단계: 정리

```bash
docker compose down
rm -f http.keytab
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| `Cannot contact any KDC for realm` | KDC를 시작하지 않음 (컨테이너를 다시 띄우면 다시 시작해야 한다) | `docker compose exec kdc krb5kdc` |
| `Client ... not found in Kerberos database` | 사용자 Principal이 없음 | `addprinc`로 등록, 철자 확인 |
| `Server ... not found in Kerberos database` | 서비스 이름이 틀림 | `listprincs`로 정확한 이름 확인 |
| `Password incorrect` | 비밀번호가 틀림 | `Spring2027`을 다시 입력 |
| `Clock skew too great` | 시계가 5분 넘게 어긋남 | NTP로 시각 맞추기 |
| `No credentials cache found` | 티켓을 받지 않았거나 kdestroy로 지움 | `kinit`으로 다시 받기 |
