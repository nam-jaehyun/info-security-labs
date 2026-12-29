# 21강 데이터베이스 보안

21강 "따라 해 보기"의 실행 순서다. 모든 권한을 가진 DB 계정을 업무별로 나누고, 뷰, 감사 로그, 통계 뷰, 열 암호화를 차례로 확인한다. 네트워크는 `internal: true`라 VM 밖으로 나가지 않는다. 이름, 전화번호, 비밀번호는 모두 실습용으로 지어낸 값이다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM, Docker와 Compose 설치됨) |
| 이미지 | mariadb:11.4 (11.4.14) |
| 네트워크 | `internal: true`라 VM 밖으로 나가지 않는다 |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `init/1-shop.sql` | 회원·주문 테이블과 모든 권한을 가진 기존 계정 (DB를 처음 실행할 때 적용된다) |
| `2-accounts.sql` | 업무별 계정과 역할, 전화번호를 마스킹한 뷰 |
| `3-audit.sql` | 감사 기능(server_audit) 켜기 |
| `4-stats.sql` | 통계 뷰 두 개 (제한 없음, 세 명 이상) |
| `5-encrypt.sql` | 전화번호를 암호화한 테이블 |
| `q.sh` | 계정을 골라 SQL 실행 |
| `audit.sh`, `ondisk.sh` | 감사 로그 보기, 데이터 파일에서 문자열 찾기 |

## 실행 순서

### 1단계: DB 실행과 기존 권한 확인

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch21-database ~/ch21 && cd ~/ch21
docker compose up -d --wait
./q.sh web_old "SELECT id, name, phone FROM members LIMIT 2"
./q.sh web_old "SHOW GRANTS"
```

### 2단계: 업무별 계정 나누기

```bash
./q.sh root 2-accounts.sql
./q.sh web "SHOW GRANTS"
./q.sh web_old "SELECT 1"
```

### 3단계: 허용하지 않은 작업의 거부 확인

```bash
./q.sh web "UPDATE orders SET status='paid' WHERE id=3"
./q.sh web "SELECT * FROM members"
./q.sh web "UPDATE orders SET amount=1 WHERE id=3"
./q.sh web "DROP TABLE orders"
```

### 4단계: 마스킹한 뷰 조회

```bash
./q.sh cs1 "SELECT * FROM members_cs LIMIT 3"
./q.sh cs1 "SELECT phone FROM members"
```

### 5단계: 감사 로그 켜기

```bash
./q.sh root 3-audit.sql
./q.sh cs1 "SELECT * FROM members_cs WHERE id=1001" > /dev/null
./q.sh web "SELECT * FROM members" > /dev/null
./audit.sh cs1
./audit.sh web
```

### 6단계: 감사 로그에서 권한 변경 찾기

```bash
./q.sh root "GRANT SELECT ON market.members TO cs_role"
./audit.sh root | grep GRANT
./q.sh root "REVOKE SELECT ON market.members FROM cs_role"
./audit.sh root | grep -c -E "GRANT|REVOKE"
```

### 7단계: 통계 뷰의 추론 공격과 최소 인원 제한

```bash
./q.sh root 4-stats.sql
./q.sh stat "SELECT * FROM stat_open"
./q.sh stat "SELECT * FROM stat_safe"
./q.sh root "REVOKE SELECT ON stat_open FROM stat@'172.16.10.%'"
./q.sh stat "SELECT * FROM stat_open"          # 권한을 회수했으므로 거부된다
```

### 8단계: 전화번호 암호화 전후의 데이터 파일 비교

```bash
./ondisk.sh members 010-0000-1001
./q.sh root 5-encrypt.sql
./ondisk.sh members_enc 010-0000-1001
./q.sh root "SELECT id, HEX(phone) AS phone FROM members_enc LIMIT 2"
./q.sh root "SELECT CAST(AES_DECRYPT(phone, 'lab-key') AS CHAR) AS p FROM members_enc"
```

### 9단계: 실습 정리

```bash
docker compose down -v && cd ~ && rm -rf ~/ch21
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| `Can't connect to server (115)` | DB가 아직 준비되지 않음 | --wait를 붙여 띄운다 |
| `ERROR 1396 CREATE USER failed` | 2-accounts.sql을 두 번 실행함 | down -v 뒤 1단계부터 한다 |
| server_audit.log가 없음 | 감사 기능을 켜지 않음 | 3-audit.sql을 실행한다 |
| 표의 줄이 어긋나 보임 | 한글의 폭이 글꼴마다 다름 | 결과는 정상이다 |
