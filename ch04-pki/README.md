# 4강 전자서명과 PKI

4강 "따라 해 보기"의 실행 순서다. P-256 키로 주문 정보에 서명하고 검증한 뒤, openssl로 사설 CA(루트 CA → 중간 CA)를 만들어 market.example.com 서버 인증서를 발급한다. 체인 검증, HTTPS 서버 접속, 인증서 폐지와 CRL, OCSP 응답까지 실습 VM에서 확인한다.

실습 CA는 이 VM 안에서만 쓴다. 실습 루트 인증서를 운영체제나 브라우저의 신뢰 저장소에 넣지 않는다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM) |
| 도구 | OpenSSL 3.0.13, curl |
| 포트 | 8443 (HTTPS 서버, 127.0.0.1에서만 받는다), 8888 (OCSP 응답 서버. `openssl ocsp`는 받는 주소를 고를 수 없어 모든 주소에서 받는다. 10단계에서 끈다) |

## 이 폴더의 파일

| 파일 | 쓰는 단계 | 내용 |
|---|---|---|
| `order.txt` | 2 | 서명할 주문 정보 (amount=38000) |
| `ext.cnf` | 3, 4 | 루트 CA(`root_ca`)와 중간 CA(`inter_ca`) 인증서의 확장 |
| `inter-ca.cnf` | 5, 8, 9 | 중간 CA의 `openssl ca` 설정과 서버 인증서(`server_cert`) 확장. CRL 주소와 OCSP 주소(http://127.0.0.1:8888)를 인증서에 넣는다 |

## 실행 순서

### 1단계: 준비

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch04-pki ~/ch04
cd ~/ch04 && ls
```

### 2단계: 전자서명과 검증

```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out shop.key
openssl pkey -in shop.key -pubout -out shop.pub
openssl dgst -sha256 -sign shop.key -out order.sig order.txt
ls -l order.sig                       # 70~72바이트
openssl dgst -sha256 -verify shop.pub -signature order.sig order.txt    # Verified OK
sed 's/38000/3800/' order.txt > bad.txt
openssl dgst -sha256 -verify shop.pub -signature order.sig bad.txt      # Verification failure
```

### 3단계: 루트 CA

```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out root.key
openssl req -x509 -new -key root.key -days 3650 -config ext.cnf \
      -extensions root_ca -subj '/O=Haneul Lab/CN=Haneul Lab Root CA' -out root.crt
openssl x509 -in root.crt -noout -subject -issuer -enddate
openssl x509 -in root.crt -noout -ext basicConstraints,keyUsage
```

### 4단계: 중간 CA

```bash
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out inter.key
openssl req -new -key inter.key \
      -subj '/O=Haneul Lab/CN=Haneul Lab Issuing CA' -out inter.csr
openssl x509 -req -in inter.csr -CA root.crt -CAkey root.key \
      -CAcreateserial -days 1825 -extfile ext.cnf -extensions inter_ca -out inter.crt
openssl x509 -in inter.crt -noout -subject -issuer -ext basicConstraints   # CA:TRUE, pathlen:0
```

### 5단계: 서버 인증서 발급

```bash
mkdir -p inter/certs; touch inter/index.txt; echo 1000 > inter/serial
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out server.key
openssl req -new -key server.key \
      -subj '/O=Haneul Market/CN=market.example.com' \
      -addext 'subjectAltName=DNS:market.example.com,DNS:www.market.example.com' \
      -out server.csr
openssl ca -config inter-ca.cnf -extensions server_cert -batch \
      -in server.csr -out server.crt
openssl x509 -in server.crt -noout -ext subjectAltName,extendedKeyUsage
```

### 6단계: 체인 검증

```bash
openssl verify -CAfile root.crt -untrusted inter.crt server.crt    # OK
openssl verify -CAfile root.crt server.crt                         # error 20
openssl verify -CAfile root.crt -untrusted inter.crt \
      -attime 1893456000 server.crt                                # error 10 (2030-01-01)
```

### 7단계: HTTPS 접속으로 체인과 이름 검증

```bash
openssl s_server -accept 127.0.0.1:8443 -cert server.crt \
      -key server.key -cert_chain inter.crt -www -quiet > /dev/null 2>&1 &
R='--resolve market.example.com:8443:127.0.0.1'
curl -s -o /dev/null -w '%{http_code}\n' $R --cacert root.crt https://market.example.com:8443/   # 200
curl -sS $R https://market.example.com:8443/                       # unable to get local issuer certificate
curl -sS --cacert root.crt https://127.0.0.1:8443/                 # no alternative certificate subject name
openssl s_client -connect 127.0.0.1:8443 -CAfile root.crt \
      -verify_hostname market.example.com </dev/null 2>&1 | grep -E ' [01] s:|return code'   # 0 (ok)
```

### 8단계: 폐지와 CRL

```bash
echo 1000 > inter/crlnumber
openssl ca -config inter-ca.cnf -revoke inter/certs/1000.pem -crl_reason keyCompromise
cut -f1,3,4 inter/index.txt
openssl ca -config inter-ca.cnf -gencrl -out inter.crl 2> /dev/null
openssl crl -in inter.crl -noout -text | grep -A1 'Serial Number'
openssl crl -in inter.crl -noout -nextupdate                       # 7일 뒤
openssl verify -crl_check -CAfile root.crt -untrusted inter.crt \
      -CRLfile inter.crl server.crt                                # error 23
```

### 9단계: OCSP

```bash
openssl x509 -in server.crt -noout -ocsp_uri
openssl ocsp -index inter/index.txt -port 8888 -CA inter.crt \
      -rsigner inter.crt -rkey inter.key > ocsp.log 2>&1 &
cat root.crt inter.crt > ca-bundle.crt
openssl ocsp -issuer inter.crt -cert server.crt \
      -url http://127.0.0.1:8888 -CAfile ca-bundle.crt              # revoked
```

응답 서버를 먼저 띄우고 나중에 폐지했다면, 폐지한 직후의 첫 응답은 good일 수 있다. 응답을 한 번 하고 나서 `inter/index.txt`가 바뀐 것을 다시 읽기 때문이다. 한 번 더 질의하면 revoked가 나온다.

### 10단계: 정리

```bash
kill %1 %2
rm -rf *.key *.pub *.sig *.csr *.crt *.crl *.srl *.log bad.txt inter
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| `Could not open file or uri for loading CA private key from ./inter.key` | `~/ch04`가 아닌 곳에서 `openssl ca` 실행 | `cd ~/ch04` |
| `error 20 at 0 depth lookup: unable to get local issuer certificate` | 중간 CA 인증서를 주지 않음 | `-untrusted inter.crt` |
| `no alternative certificate subject name matches target host name` | SAN에 없는 이름(IP)으로 접속 | `--resolve`로 이름 접속 |
| 폐지했는데 OCSP 응답이 good | 응답 서버가 폐지 전에 읽은 index.txt로 응답 | 한 번 더 질의하거나 응답 서버 재시작 |
| `bind: Address already in use` | 앞 실행의 서버가 8443·8888번 포트를 사용 | `ss -ltnp`로 PID를 찾아 `kill`. 같은 셸이면 `kill %1 %2` |
