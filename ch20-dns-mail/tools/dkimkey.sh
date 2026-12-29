#!/bin/bash
# DKIM 키 쌍이 없으면 만들고, DNS에 올릴 공개 키 한 줄을 출력한다. 화면에 맞추려고 1024비트로 짧게 만든다. 실제로는 2048비트를 쓴다
[ -s /keys/dkim.key ] || { openssl genrsa -traditional -out /keys/dkim.key 1024 2>/dev/null; chmod 600 /keys/dkim.key; }
echo "v=DKIM1; k=rsa; p=$(openssl rsa -in /keys/dkim.key -pubout -outform DER 2>/dev/null | base64 -w0)"
