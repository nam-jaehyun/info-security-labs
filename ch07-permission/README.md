# 7강 계정과 권한

7강 "따라 해 보기"의 실행 순서다. 실습 VM에서 계정을 점검하고, umask, SetUID, Sticky Bit, SetGID가 동작하는 방식을 확인한다. SetUID 파일 목록을 기준과 비교해 달라진 파일을 찾는다.

이 실습은 계정과 권한을 바꾼다. 실습 VM에서만 하고, 만든 계정과 폴더는 9단계에서 지운다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM) |
| 도구 | gcc 13.3.0. 1단계에서 설치한다 |

## 이 폴더의 파일

| 파일 | 쓰는 단계 | 내용 |
|---|---|---|
| `showid.c` | 4, 6 | real UID와 effective UID를 출력만 하는 프로그램 |
| `suidcheck.sh` | 6 | SetUID·SetGID 파일 목록을 저장하고(`save`) 지금과 비교한다(`check`) |

## 실행 순서

### 1단계: 실습 파일 준비

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch07-permission ~/ch07 && cd ~/ch07
sudo apt-get install -y -qq gcc libc6-dev > /dev/null 2>&1
```

### 2단계: 계정 점검하기

```bash
sudo useradd -m -s /bin/bash order1
sudo useradd -m -s /bin/bash ops1
grep -E '^(root|www-data|order1):' /etc/passwd
awk -F: '$3 == 0 {print $1}' /etc/passwd                 # UID 0은 root 하나
sudo awk -F: '$2 == "" {print $1}' /etc/shadow | wc -l   # 빈 비밀번호 0개
grep -c nologin /etc/passwd
```

### 3단계: umask 바꿔 보기

```bash
umask 022; touch a.txt; mkdir a.dir
umask 027; touch b.txt; mkdir b.dir
umask 022
stat -c '%a %A %n' a.txt b.txt a.dir b.dir
```

### 4단계: SetUID의 동작 확인

```bash
gcc -o showid showid.c && ./showid
sudo chown root:root showid && sudo chmod 4755 showid && ls -l showid
./showid                                                 # effective UID = 0
sudo chmod u-s showid && ./showid
```

### 5단계: 시스템의 SetUID 파일 찾기

```bash
find /usr/bin -xdev -perm -4000 -type f 2>/dev/null | sort
getcap /usr/bin/ping
```

### 6단계: 기준 목록과 비교하기

```bash
sudo ./suidcheck.sh save
sudo chmod u+s showid
sudo ./suidcheck.sh check                                # showid가 나온다
sudo chmod u-s showid && sudo ./suidcheck.sh check
```

`suidcheck.sh`의 파일 수는 서버에 설치한 패키지와 내려받은 컨테이너 이미지에 따라 다르다. 결과에서 `>`는 기준 목록에 없던 줄, `<`는 기준 목록에만 있는 줄이다.

### 7단계: Sticky Bit의 삭제 제한 확인

```bash
sudo mkdir -m 777 /srv/share
sudo -u order1 touch /srv/share/report.txt
sudo -u ops1 rm -f /srv/share/report.txt                 # 지워진다
sudo chmod 1777 /srv/share
sudo -u order1 touch /srv/share/report.txt
sudo -u ops1 rm -f /srv/share/report.txt                 # Operation not permitted
```

### 8단계: SetGID로 팀 폴더 만들기

```bash
sudo groupadd orders && sudo usermod -aG orders order1
sudo mkdir /srv/orders && sudo chgrp orders /srv/orders
sudo chmod 2770 /srv/orders
sudo -u order1 touch /srv/orders/today.csv && sudo ls -l /srv/orders
sudo -u ops1 ls /srv/orders                              # Permission denied
```

새 파일의 권한은 664다. 계정과 기본 그룹의 이름이 같으면 Ubuntu의 pam_umask가 umask를 002로 바꾸기 때문이다.

### 9단계: 정리

```bash
sudo rm -r /srv/share /srv/orders
sudo userdel -r order1 2>/dev/null; sudo userdel -r ops1 2>/dev/null
sudo groupdel orders
cd ~ && sudo rm -rf ~/ch07
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| chmod 4755를 했는데 s가 사라짐 | chown이 SetUID를 지운다 | chown을 먼저, chmod를 나중에 |
| effective UID가 바뀌지 않음 | nosuid로 마운트된 공간 | `findmnt -T .` 로 옵션 확인 |
| 권한에 대문자 S가 보임 | 그 자리에 x가 없음 | 소유자 자리면 `chmod u+x`, 그룹 자리면 `chmod g+x` |
| find 결과가 너무 많음 | 컨테이너 이미지까지 검색 | /var/lib/containerd(예전 저장 방식이면 /var/lib/docker)를 빼고 찾기 |
| Permission denied가 섞여 나옴 | 읽지 못하는 디렉터리 | sudo로 실행하거나 2>/dev/null |
| 그룹에 넣었는데 접근 안 됨 | 이미 로그인한 세션 | 다시 로그인 |
