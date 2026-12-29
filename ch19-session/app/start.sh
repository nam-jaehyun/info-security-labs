#!/bin/bash
# usage: start.sh old|new   인증서를 만들고 nginx와 앱을 함께 띄운다
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 30 -subj "/CN=$1.example.com" \
    -keyout /etc/nginx/web.key -out /etc/nginx/web.crt 2>/dev/null
cp "/conf/$1.conf" /etc/nginx/conf.d/site.conf
nginx && exec python3 -u /app/shop.py "$1"
