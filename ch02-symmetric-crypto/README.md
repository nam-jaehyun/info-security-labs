# 2강 대칭 키 암호

2강 "따라 해 보기"의 실행 순서다. openssl과 작은 Python 스크립트로 시저 암호의 전수 공격, AES로 백업 파일 암호화, 솔트와 IV, PKCS#7 패딩, ECB의 패턴 노출, CBC와 GCM의 변조 탐지 차이, 알고리즘별 속도를 확인한다. 컨테이너는 쓰지 않고 실습 VM에서 바로 한다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM) |
| 도구 | OpenSSL 3.0.13, Python 3.12, python3-cryptography 41.0.7 (Ubuntu 24.04 Server에 기본 설치) |

## 이 폴더의 파일

| 파일 | 쓰는 단계 | 내용 |
|---|---|---|
| `members.csv` | 3, 4, 7 | 가상의 회원 20명 백업 파일 (1,145바이트). 이름과 연락처는 지어낸 값이다 |
| `caesar.py` | 2 | 시저 암호 암호화(`enc`), 복호화(`dec`), 25개 키 전수 공격(`crack`) |
| `make_logo.py` | 6 | 같은 색이 넓게 이어지는 256 × 128 그림을 PPM 파일로 만든다 |
| `blocks.py` | 6 | 파일을 16바이트 블록으로 나눠 서로 다른 블록 수를 센다 |
| `gcm_demo.py` | 7 | AES-GCM으로 암호화한 뒤 암호문 1비트를 바꿔 복호화가 거부되는지 본다 |

## 실행 순서

### 1단계: 준비

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch02-symmetric-crypto ~/ch02
cd ~/ch02
openssl version
```

### 2단계: 시저 암호와 전수 공격

```bash
python3 caesar.py enc 3 "SPRING SALE STARTS MONDAY"      # VSULQJ VDOH VWDUWV PRQGDB
python3 caesar.py crack "VSULQJ VDOH VWDUWV PRQGDB" | head -5
```

### 3단계: 백업 파일을 AES로 암호화

```bash
export BACKUP_PW='Haneul#Backup2027'
openssl enc -aes-256-cbc -pbkdf2 -salt -pass env:BACKUP_PW \
      -in members.csv -out members.csv.enc
ls -l members.csv members.csv.enc                          # 1145, 1168
xxd members.csv.enc | head -2                              # Salted__ + 솔트 8바이트
openssl enc -d -aes-256-cbc -pbkdf2 -pass env:BACKUP_PW \
      -in members.csv.enc -out restored.csv
cmp members.csv restored.csv && echo same
```

`-pbkdf2`의 기본 반복 횟수는 1만 번이다. 실제 백업에는 `-iter 600000`처럼 늘리고, 복호화할 때도 같은 값을 쓴다.

### 4단계: 같은 파일을 두 번 암호화한 결과 비교

```bash
for f in a b; do openssl enc -aes-256-cbc -pbkdf2 \
      -pass env:BACKUP_PW -in members.csv -out $f.enc; done
sha256sum a.enc b.enc                                      # 두 값이 다르다
openssl enc -aes-256-cbc -pbkdf2 -pass env:BACKUP_PW -P    # 두 번 실행해 솔트·키·IV 비교
```

### 5단계: 블록 크기와 PKCS#7 패딩

실습용으로 키와 IV를 직접 정한다. 실제로는 무작위로 만든다.

```bash
K=000102030405060708090a0b0c0d0e0f
IV=00000000000000000000000000000000
printf 'coupon=3000;exp' | openssl enc -aes-128-cbc -K $K -iv $IV | wc -c     # 16
printf 'coupon=3000;exp1' | openssl enc -aes-128-cbc -K $K -iv $IV | wc -c    # 32
printf 'coupon=3000;exp' | openssl enc -aes-128-cbc -K $K -iv $IV \
      | openssl enc -d -aes-128-cbc -K $K -iv $IV -nopad | xxd                 # 끝 바이트 01
```

### 6단계: ECB로 그림 암호화

```bash
python3 make_logo.py logo.ppm
head -c 15 logo.ppm > head.bin; tail -c +16 logo.ppm > body.bin
openssl enc -aes-128-ecb -K $K -nopad -in body.bin -out body.ecb
openssl enc -aes-128-cbc -K $K -iv $IV -nopad -in body.bin -out body.cbc
python3 blocks.py body.bin body.ecb body.cbc       # 36, 36, 6144
cat head.bin body.ecb > logo-ecb.ppm
cat head.bin body.cbc > logo-cbc.ppm
```

`logo-ecb.ppm`과 `logo-cbc.ppm`을 내 컴퓨터로 옮겨(`scp`) 그림 뷰어로 열면, ECB는 원래 모양이 보이고 CBC는 잡음처럼 보인다.

### 7단계: 암호문 변조와 탐지 (CBC와 GCM)

```bash
cp members.csv.enc tampered.enc
printf '\xff' | dd of=tampered.enc bs=1 seek=100 \
      conv=notrunc status=none
openssl enc -d -aes-256-cbc -pbkdf2 -pass env:BACKUP_PW \
      -in tampered.enc -out t.csv; echo exit=$?            # exit=0 (오류 없음)
cmp -l members.csv t.csv | awk '{print $1}' | tr '\n' ' '   # 81~96, 101
python3 gcm_demo.py                                         # InvalidTag
```

### 8단계: 알고리즘과 운영 모드별 속도 비교

```bash
for c in aes-128-gcm aria-128-cbc des-ede3-cbc; do
      openssl speed -evp $c -seconds 2 -bytes 16384 2>/dev/null | tail -1
    done
grep -o -m1 -w aes /proc/cpuinfo
```

결과는 CPU마다 다르다. 검증한 VM에서는 AES-128-GCM이 초당 약 11.7GB, ARIA-128-CBC가 약 93MB, 3DES-CBC가 약 19MB였다.

### 9단계: 정리

```bash
rm -f *.enc restored.csv t.csv head.bin body.* logo*.ppm
unset BACKUP_PW
```

## 자주 만나는 오류

| 메시지 | 원인 | 해결 |
|---|---|---|
| `bad decrypt` | 비밀번호나 `-pbkdf2`가 암호화할 때와 다름, 또는 마지막 블록이 깨짐 | 같은 비밀번호와 옵션으로 복호화 |
| `*** WARNING : deprecated key derivation used.` | `-pbkdf2` 없이 비밀번호를 씀 | `-pbkdf2`를 붙인다 |
| `enc: AEAD ciphers not supported` | `openssl enc`는 GCM을 지원하지 않음 | `gcm_demo.py`처럼 라이브러리를 쓴다 |
| `Error setting cipher SEED-CBC` | SEED는 legacy provider에 들어 있음 | `-provider legacy -provider default`를 붙인다 |
| `hex string is too short, padding with zero bytes to length` | `-K` 값이 키 길이보다 짧음 | 128비트 키는 16진수 32자리 |
| `wrong final block length` | `-nopad`로 16의 배수가 아닌 파일을 암호화 | 패딩을 쓰거나 길이를 맞춘다 |
