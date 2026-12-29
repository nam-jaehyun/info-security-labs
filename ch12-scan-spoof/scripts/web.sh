#!/bin/bash
# 80번은 열고, 3306번은 방화벽으로 막고, 나머지는 닫힌 상태로 둔다. 접속을 시도한 주소와 포트는 web.nft가 기록한다
nft -f /lab/web.nft
mkdir -p /srv && echo "haneul market" > /srv/index.html
cd /srv && exec python3 -m http.server 80
