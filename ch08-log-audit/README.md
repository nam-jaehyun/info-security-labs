# 8강 로그와 감사

8강 "따라 해 보기"의 실행 순서다. 로그인 실패를 만들어 추적하고, 가상의 SSH 로그에서 의심스러운 접속을 찾고, auditd로 회원 파일을 읽은 계정을 확인한다.

이 실습은 감사 규칙과 계정을 바꾼다. 실습 VM에서만 하고 9단계에서 되돌린다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM) |
| 도구 | auditd. 1단계에서 설치한다. rsyslog와 Python 3.12는 이미 있다 |

## 이 폴더의 파일

| 파일 | 쓰는 단계 | 내용 |
|---|---|---|
| `auth-sample.log` | 5, 8 | 가상의 SSH 인증 기록 40줄. 외부 주소는 문서용 대역이다 |
| `failcount.py` | 5, 8 | 주소별 실패 횟수를 세고, 실패 뒤에 로그인한 주소를 표시한다 |
| `market.rules` | 6 | 회원 파일과 계정 파일을 감시하는 auditd 규칙. `-w` 대신 새 매뉴얼이 권하는 `-a always,exit` 형식으로 썼다 |

## 실행 순서

### 1단계: 실습 파일과 계정 준비

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch08-log-audit ~/ch08 && cd ~/ch08
sudo apt-get install -y -qq auditd > /dev/null 2>&1
systemctl is-active auditd rsyslog systemd-journald
sudo useradd -m -s /bin/bash order1; sudo useradd -m -s /bin/bash ops1
sudo mkdir -p /srv/market
printf 'member,name,phone\n1001,Kim,010-0000-1001\n' | sudo tee /srv/market/members.csv > /dev/null
```

### 2단계: 로그인 기록 보기

```bash
last -n 1 | head -1
lastlog -u order1
ls -l /var/log/wtmp /var/log/btmp /var/log/lastlog /var/log/auth.log
```

### 3단계: logger로 로그 남기기

```bash
logger -p auth.warning -t market 'login test from lab'
sudo tail -n 5 /var/log/auth.log | grep "$(hostname) market" | cut -d' ' -f2-
sudo journalctl -t market -n 1 -o json-pretty | grep -E 'PRIORITY|FACILITY|"_UID|MESSAGE"'
```

### 4단계: 로그인 실패를 만들고 추적하기

```bash
ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new nobody1@127.0.0.1 id
echo wrong | su ops1 -c id
sudo grep -aE '\]: (Invalid user|FAILED SU)' /var/log/auth.log | tail -2 | cut -d' ' -f2-
sudo lastb | head -2
```

### 5단계: 표본 로그에서 침입 찾기

```bash
head -1 auth-sample.log | cut -c34-
python3 failcount.py auth-sample.log
grep 198.51.100.23 auth-sample.log | tail -1 | cut -c34-
```

### 6단계: 회원 파일에 감사 규칙 적용하기

```bash
sudo cp market.rules /etc/audit/rules.d/
sudo augenrules --load > /dev/null
sudo auditctl -l | cut -d' ' -f3-
sudo -u ops1 cat /srv/market/members.csv > /dev/null
sudo -u ops1 sh -c 'echo x >> /srv/market/members.csv'
```

`auditctl -l`의 출력은 앞의 `-a always,exit`를 잘라서 본다. `-S all`은 규칙에 시스템 콜을 적지 않으면 붙는 표시이고, 실제로는 `perm`에 맞는 시스템 콜만 확인한다.

### 7단계: auid로 최초 로그인 계정 찾기

```bash
sudo ausearch -k members -i | grep type=SYSCALL | tail -2 \
      | grep -oP '\b(success|auid|uid|exe)=\S+' | paste - - - -
sudo useradd temp9 && sleep 1
sudo ausearch -k account -i | grep type=SYSCALL | grep comm=useradd | tail -1 \
      | grep -oP '\b(success|auid|uid|exe)=\S+' | paste - - - -
```

### 8단계: 해시로 로그 변조 확인하기

```bash
cp auth-sample.log copy.log && sed -i '/198.51.100.23/d' copy.log
python3 failcount.py copy.log
sha256sum auth-sample.log copy.log | cut -c1-16,65-
```

### 9단계: 감사 규칙과 실습 계정 삭제

`auditctl -D`는 실습 규칙만이 아니라 모든 감사 규칙을 지운다. 운영 서버에서는 `auditctl -D -k members`처럼 키를 지정해 지운다.

```bash
sudo rm /etc/audit/rules.d/market.rules
sudo augenrules --load > /dev/null
sudo auditctl -D
sudo userdel temp9; sudo userdel -r order1 2>/dev/null
sudo userdel -r ops1 2>/dev/null
sudo rm -r /srv/market && cd ~ && rm -rf ~/ch08
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| journalctl에 일부만 보임 | 자기 로그만 볼 수 있음 | `sudo journalctl` |
| `lastb: Permission denied` | btmp는 root와 utmp 그룹만 읽음 | `sudo lastb` |
| ausearch 결과가 <no matches> | 규칙보다 먼저 접근했거나 아직 기록되지 않음 | auditctl -l 확인 뒤 다시 접근 |
| auid가 unset 또는 4294967295 | 로그인 없이 시작한 서비스 | 서비스라면 정상. uid와 exe로 판단 |
| 시간이 9시간 다름 | 서버는 UTC, 표본은 한국 시간 | 시간대(+00:00, +09:00) 확인 |
| auth.log가 없음 | rsyslog 미설치 또는 중지 | journalctl로 보거나 rsyslog 점검 |
