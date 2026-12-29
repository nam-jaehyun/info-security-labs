#!/bin/bash
# 실습용 인증서를 만들고 443번에서 TLS 1.2와 1.3을 모두 받는 서버를 연다
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 30 \
    -subj "/CN=market.example.com" -addext "subjectAltName=DNS:market.example.com" \
    -keyout /tmp/web.key -out /tmp/web.crt 2>/dev/null
exec openssl s_server -accept 443 -cert /tmp/web.crt -key /tmp/web.key -www -quiet
