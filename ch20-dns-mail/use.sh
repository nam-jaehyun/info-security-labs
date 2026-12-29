#!/bin/bash
# usage: ./use.sh open|safe|dnssec   ns1의 설정을 바꿔 다시 띄운다. dnssec은 서명 키를 새로 만드므로 client가 받아 둔 이전 공개 키를 지운다
[ "$1" = dnssec ] && docker compose exec -T client rm -f /keys/anchor </dev/null
sed -i "s/primary-[a-z]*/primary-$1/" compose.yaml
docker compose up -d ns1 2>&1 | tail -1 && sleep 3
