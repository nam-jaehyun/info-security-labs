#!/bin/bash
# usage: ./watch.sh <ext|wg0>   laptop이 업무 서버에 접속하는 동안 gw의 외부 인터페이스(ext)나 터널 인터페이스(wg0)를 지나는 패킷을 보여 준다
CAP=$(mktemp); trap 'rm -f "$CAP"' EXIT
if [ "$1" = wg0 ]; then IF=wg0; F="tcp port 80"
else IF=$(docker compose exec -T gw ip -br -4 addr </dev/null | awk '/203\.0\.113\.254/{sub(/@.*/,"",$1); print $1}'); F="udp port 51820"; fi
docker compose exec -T gw timeout 4 tcpdump -ni "$IF" -A -c 12 "$F" </dev/null 2>/dev/null > "$CAP" &
sleep 1.5
docker compose exec -T laptop curl -s -m 2 http://172.16.20.20/orders.txt </dev/null >/dev/null
wait
grep -aE '^[0-9:.]+ IP' "$CAP" | cut -d' ' -f2- | head -6
echo "--- 'orders today'가 보인 줄: $(grep -ac 'orders today' "$CAP")"
