#!/bin/bash
# 사내 업무 서버: 주문 요약 한 줄을 평문 HTTP로 돌려준다. 돌아가는 길은 VPN 게이트웨이다
ip route replace default via 172.16.20.254
mkdir -p /srv && echo "orders today: 128, waiting: 7" > /srv/orders.txt
cd /srv && exec python3 -m http.server 80
