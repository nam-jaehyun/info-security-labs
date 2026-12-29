# 3강 공개 키 암호와 해시

3강 "따라 해 보기"의 실행 순서다. 작은 수로 Diffie-Hellman과 RSA의 원리를 계산한 뒤, openssl로 X25519 키 교환, 2048비트 RSA 키 쌍과 OAEP 암호화, 여러 해시 함수, 생일 문제에 따른 충돌 횟수, HMAC을 확인한다. 실습 VM에서 바로 한다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM) |
| 도구 | OpenSSL 3.0.13, Python 3.12 |

## 이 폴더의 파일

| 파일 | 쓰는 단계 | 내용 |
|---|---|---|
| `order.txt` | 7, 9 | PG사에 보낼 가상의 주문 정보 |
| `dh_small.py` | 2 | p = 23, g = 5로 보는 Diffie-Hellman |
| `rsa_small.py` | 4 | p = 17, q = 23으로 보는 RSA 키 생성과 암호화 |
| `birthday.py` | 8 | SHA-256 값의 앞 n비트만 쓰는 짧은 해시에서 충돌이 나올 때까지 시도 |

## 실행 순서

### 1단계: 준비

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch03-pubkey-hash ~/ch03
cd ~/ch03 && ls
cat order.txt
```

### 2단계: 작은 수로 보는 키 교환

```bash
python3 dh_small.py          # 두 쪽 모두 2
```

### 3단계: X25519로 실제 키 교환

```bash
openssl genpkey -algorithm X25519 -out shop.key
openssl pkey -in shop.key -pubout -out shop.pub
openssl genpkey -algorithm X25519 -out pg.key
openssl pkey -in pg.key -pubout -out pg.pub
openssl pkeyutl -derive -inkey shop.key -peerkey pg.pub -out s1.bin
openssl pkeyutl -derive -inkey pg.key -peerkey shop.pub -out s2.bin
xxd -p -c 32 s1.bin; xxd -p -c 32 s2.bin    # 두 줄이 같다
```

### 4단계: 작은 수로 보는 RSA

```bash
python3 rsa_small.py 120     # 120 → 171 → 120
```

### 5단계: 2048비트 RSA 키 쌍

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 \
      -out pgrsa.key -quiet
openssl pkey -in pgrsa.key -pubout -out pgrsa.pub
openssl pkey -pubin -in pgrsa.pub -text -noout | head -3
openssl pkey -pubin -in pgrsa.pub -text -noout | tail -1    # Exponent: 65537
ls -l pgrsa.key pgrsa.pub                                   # 개인 키는 -rw-------
```

### 6단계: 세션 키를 RSA로 보내기

```bash
openssl rand -out session.key 32
openssl pkeyutl -encrypt -pubin -inkey pgrsa.pub \
      -pkeyopt rsa_padding_mode:oaep -in session.key -out session.key.enc
ls -l session.key session.key.enc                           # 32, 256
openssl pkeyutl -decrypt -inkey pgrsa.key \
      -pkeyopt rsa_padding_mode:oaep -in session.key.enc -out session.key.dec
cmp session.key session.key.dec && echo same
head -c 300 /dev/urandom > big.bin
openssl pkeyutl -encrypt -pubin -inkey pgrsa.pub \
      -pkeyopt rsa_padding_mode:oaep -in big.bin -out big.enc   # data too large for key size
```

### 7단계: 해시 값 계산

```bash
sha256sum order.txt
sed 's/38000/3800/' order.txt > order2.txt
sha256sum order2.txt
md5sum order.txt; sha1sum order.txt
openssl dgst -sha3-256 order.txt
```

### 8단계: 생일 문제로 충돌 찾기

```bash
python3 birthday.py 32
python3 birthday.py 24 200
python3 birthday.py 32 20
python3 birthday.py 40 3      # 몇 초 걸린다
```

충돌까지의 시도 횟수는 회차마다 다르고, 평균은 약 1.25 × 2^(n/2)번 근처다. 스크립트가 만드는 메시지가 정해져 있으므로 다시 실행해도 같은 값이 나온다.

### 9단계: HMAC으로 변조 확인

```bash
export PG_KEY='pg-shared-7f3a'
openssl dgst -sha256 -hmac "$PG_KEY" order.txt
sed 's/38000/3800/' order.txt > bad.txt
openssl dgst -sha256 -hmac "$PG_KEY" bad.txt
openssl dgst -sha256 -hmac wrong-key order.txt
```

### 10단계: 정리

```bash
rm -f *.key *.pub *.bin *.enc *.dec order2.txt bad.txt
unset PG_KEY
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| `Could not read private key from pgrsa.pub` | 공개 키로 암호화할 때 `-pubin`을 빠뜨림 | `-pubin`을 붙인다 |
| `data too large for key size` | RSA 한 번에 넣을 수 있는 양(2048비트, OAEP-SHA1이면 214바이트)을 넘음 | 세션 키만 RSA로 보내고 데이터는 AES로 |
| 오류 없이 엉뚱한 값이 나옴 (길이도 매번 다르다) | 복호화할 때 `-pkeyopt rsa_padding_mode:oaep`를 빠뜨림 | 암호화와 같은 패딩 옵션 |
| `operation not supported for this keytype` | X25519 키와 RSA 키를 섞어 `-derive` | 양쪽 모두 X25519 키를 쓴다 |
| `Command 'sha3sum' not found` | SHA-3 전용 명령이 없음 | `openssl dgst -sha3-256` |
