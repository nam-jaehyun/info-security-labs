# 5강 인증과 접근 통제

5강 "따라 해 보기"의 실행 순서다. 실습 VM에 주문팀(order1)과 운영팀(ops1) 계정을 만들어 비밀번호가 /etc/shadow에 저장되는 형식을 보고, 솔트와 키 스트레칭의 효과를 잰다. 이어서 같은 계정으로 파일 권한(DAC), ACL, sudo 권한(RBAC)을 적용한다.

이 실습은 계정, 그룹, sudo 설정을 바꾼다. 실습 VM에서만 하고 9단계에서 모두 되돌린다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM) |
| 패키지 | `acl`(setfacl, getfacl), `whois`(mkpasswd). 1단계에서 설치한다 |

## 이 폴더의 파일

| 파일 | 쓰는 단계 | 내용 |
|---|---|---|
| `leaked.txt` | 4 | 솔트 없이 SHA-256으로 저장했던 회원 비밀번호 (가상의 유출 데이터) |
| `words.txt` | 4 | 흔한 비밀번호 7개 |
| `crack.py` | 4 | words.txt의 해시를 미리 계산해 leaked.txt와 대조하는 사전 공격 |
| `stretch.py` | 5 | SHA-256, 솔트를 붙인 SHA-256, PBKDF2-SHA256 600,000회가 1초에 확인하는 후보 수. 번갈아 다섯 번 재고 가장 빠른 값을 쓴다 |

## 실행 순서

### 1단계: 준비

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch05-auth-access ~/ch05 && cd ~/ch05 && ls
sudo apt-get install -y -qq acl whois > /dev/null   # 서비스 재시작 안내가 나오면 그대로 두어도 된다
```

### 2단계: 계정 생성과 저장 형식 확인

```bash
sudo useradd -m -s /bin/bash order1
sudo useradd -m -s /bin/bash ops1
echo 'order1:Spring#2027' | sudo chpasswd
echo 'ops1:Spring#2027' | sudo chpasswd
sudo grep -E '^(order1|ops1):' /etc/shadow | cut -d: -f1-3     # $y$ (yescrypt), 솔트가 다르다
grep pam_unix.so /etc/pam.d/common-password
```

### 3단계: 솔트

```bash
mkpasswd -m sha-512 -S haneulSALT 'Spring#2027' | cut -c1-64   # 두 번 해도 같다
mkpasswd -m sha-512 'Spring#2027' | cut -c1-64                 # 매번 새 솔트
mkpasswd -m yescrypt 'Spring#2027'
```

### 4단계: 사전 공격

```bash
grep -v '^#' leaked.txt | cut -c1-40
python3 crack.py leaked.txt words.txt
```

### 5단계: 키 스트레칭

```bash
python3 stretch.py
time mkpasswd -m sha-512 -R 5000 x > /dev/null
time mkpasswd -m sha-512 -R 2000000 x > /dev/null
```

### 6단계: DAC

```bash
sudo groupadd orders && sudo usermod -aG orders order1
sudo mkdir -p /srv/market
echo 'order_id=20270115-0042 amount=38000' | sudo tee /srv/market/orders.csv
sudo chown root:orders /srv/market/orders.csv
sudo chmod 640 /srv/market/orders.csv && ls -l /srv/market/orders.csv
sudo -u order1 cat /srv/market/orders.csv      # 읽힌다
sudo -u ops1 cat /srv/market/orders.csv        # Permission denied
```

### 7단계: ACL로 특정 사용자에게 권한 추가하기

```bash
sudo setfacl -m u:ops1:r /srv/market/orders.csv
getfacl -p /srv/market/orders.csv | grep -E 'ops1|mask'
sudo -u ops1 cat /srv/market/orders.csv        # 읽힌다
sudo setfacl -m m::--- /srv/market/orders.csv
getfacl -p /srv/market/orders.csv | grep effective   # ops1과 group:: 모두 #effective:---
sudo -u order1 cat /srv/market/orders.csv      # orders 그룹도 Permission denied
```

### 8단계: sudo로 역할에 권한 주기

```bash
sudo groupadd ops && sudo usermod -aG ops ops1
echo '%ops ALL=(root) NOPASSWD: /usr/bin/systemctl is-active ssh' \
      | sudo tee /etc/sudoers.d/ops
sudo chmod 440 /etc/sudoers.d/ops && sudo visudo -cf /etc/sudoers.d/ops
sudo -u ops1 sudo -n systemctl is-active ssh            # active
echo 'Spring#2027' | sudo -u ops1 sudo -S -p '' cat /etc/shadow 2>&1 \
      | cut -d' ' -f1-12                                # not allowed
sudo -l -U order1                                       # order1에게는 허용된 명령이 없다
```

### 9단계: 실습 계정과 설정 삭제

```bash
sudo rm /etc/sudoers.d/ops /srv/market/orders.csv
sudo rmdir /srv/market
sudo userdel -r order1 2>/dev/null; sudo userdel -r ops1 2>/dev/null
sudo groupdel orders; sudo groupdel ops
id ops1                                        # no such user
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| `Command 'setfacl' not found` | acl 패키지가 없음 | `sudo apt-get install acl` |
| `Command 'mkpasswd' not found` | whois 패키지가 없음 | `sudo apt-get install whois` |
| ACL을 줬는데 Permission denied | mask가 권한을 막음 (`#effective`) | `sudo setfacl -m m::r /srv/market/orders.csv` |
| 그룹에 넣었는데 권한이 없음 | 이미 로그인한 세션은 새 그룹을 모름 | 다시 로그인 |
| `sudo: a password is required` | NOPASSWD로 허용한 명령이 아님 (`-n`은 비밀번호를 묻지 않고 끝낸다) | `sudo -l`로 허용 목록 확인 |
| sudoers의 규칙이 적용되지 않음 | 문법이 틀린 규칙은 무시됨 | `sudo visudo -cf /etc/sudoers.d/ops`로 검사 |
