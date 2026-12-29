# 11강 서버 보안 설정

11강 "따라 해 보기"의 실행 순서다. 점검 스크립트로 취약한 설정을 찾고, SSH와 비밀번호 규칙을 강화한 뒤 다시 점검한다.

접속 설정을 바꾸는 실습이다. 끝날 때까지 연결된 창을 하나 더 열어 두고, 새 창에서 접속되는지 확인한 뒤 넘어간다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM) |
| 도구 | libpam-pwquality, libpwquality-tools. 1단계에서 설치한다 |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `check.sh` | 설정 열 가지를 기준과 비교해 양호·취약을 출력한다 |
| `10-market.conf` | SSH 기준. `/etc/ssh/sshd_config.d/`에 둔다 |
| `market-pw.conf` | 비밀번호 기준. `/etc/security/pwquality.conf.d/`에 둔다 |

## 실행 순서

### 1단계: 실습 파일 준비

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch11-hardening ~/ch11 && cd ~/ch11
sudo apt-get update -qq
sudo apt-get install -y -qq libpam-pwquality libpwquality-tools
```

### 2단계: 바꾸기 전 점검

```bash
sudo ./check.sh
```

열 항목 중 다섯 개가 취약으로 나온다. 다른 이미지로 만든 VM에서는 처음 값이 다를 수 있다.

### 3단계: 열린 포트 확인하기

```bash
sudo ss -tlnp
systemctl list-unit-files --type=service --state=enabled --no-legend | wc -l
```

### 4단계: SSH 설정 강화하기

`sshusers` 그룹에 내 계정을 먼저 넣는다. 순서가 바뀌면 새로 접속할 수 없다.

```bash
sudo groupadd sshusers && sudo usermod -aG sshusers "$USER"
sudo cp 10-market.conf /etc/ssh/sshd_config.d/
sudo sshd -t && echo syntax ok
sudo sshd -T | grep -E '^(permitroot|passwordauth|x11forw|maxauth|clientalivei|allowgroups)'
sudo systemctl reload ssh
```

지금 창은 그대로 두고, 새 창에서 접속되는지 확인한다.

### 5단계: 비밀번호 규칙 적용하기

```bash
sudo mkdir -p /etc/security/pwquality.conf.d
sudo cp market-pw.conf /etc/security/pwquality.conf.d/
echo market123 | pwscore
echo password1234 | pwscore
echo 'green-apple-river-42' | pwscore
```

password1234는 12자이고 사전 검사도 통과한다. 금지 목록(`badwords`)에 password를 더하고 다시 평가한다.

```bash
grep pwquality /etc/pam.d/common-password
echo 'badwords = password' | sudo tee -a /etc/security/pwquality.conf.d/market-pw.conf
echo password1234 | pwscore
echo 'green-apple-river-42' | pwscore
```

### 6단계: 보안 업데이트 확인하기

```bash
apt list --upgradable 2>/dev/null | grep -c security
grep -v '^//' /etc/apt/apt.conf.d/20auto-upgrades
```

### 7단계: 바꾼 뒤 다시 점검

```bash
sudo ./check.sh
```

### 8단계: 정리

```bash
sudo rm /etc/ssh/sshd_config.d/10-market.conf
sudo rm /etc/security/pwquality.conf.d/market-pw.conf
sudo sshd -t && sudo systemctl reload ssh
sudo groupdel sshusers
sudo ./check.sh | tail -1
cd ~ && rm -rf ~/ch11
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| 새 접속이 Permission denied | 계정이 sshusers 그룹에 없음 | `sudo usermod -aG sshusers 계정` |
| SSH 설정을 바꿨는데 그대로임 | 먼저 읽은 다른 파일의 값이 적용됨 | `sudo sshd -T`로 확인하고 파일 이름의 앞 숫자를 작게. `AllowGroups`는 여러 파일의 값이 모두 더해진다 |
| sshd -t에서 Bad configuration | 설정 이름이나 값의 오타 | 표시된 줄의 이름이나 값을 고친다 |
| 짧은 비밀번호가 설정됨 | root가 바꾸면 경고만 한다 | 일반 계정으로 passwd 실행 |
| 점검 값이 비어 있음 | sudo 없이 실행 | `sudo ./check.sh` |
