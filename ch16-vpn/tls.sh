#!/bin/bash
# usage: ./tls.sh <1.2|1.3>   laptop이 web에 HTTPS로 접속하는 동안 핸드셰이크를 순서대로 보여 준다
docker compose exec -T web timeout 5 tshark -i eth0 -f 'tcp port 443' -w /tmp/t.pcap </dev/null >/dev/null 2>&1 &
sleep 2.5
docker compose exec -T laptop curl -sk --tlsv$1 --tls-max $1 --resolve market.example.com:443:203.0.113.10 \
    https://market.example.com/ </dev/null >/dev/null
wait
docker compose exec -T web tshark -r /tmp/t.pcap -Y tls -T fields -E separator='|' \
    -e ip.src -e _ws.col.Info </dev/null 2>/dev/null | sed -e 's/203.0.113.50|/laptop → /' -e 's/203.0.113.10|/web    → /'
docker compose exec -T web tshark -r /tmp/t.pcap -Y tls.handshake.type==1 -T fields \
    -e tls.handshake.extensions_server_name </dev/null 2>/dev/null | sed 's/^/--- 보이는 서버 이름(SNI): /'
echo "--- 보이는 인증서: $(docker compose exec -T web tshark -r /tmp/t.pcap -Y tls.handshake.type==11 </dev/null 2>/dev/null | wc -l | tr -d ' ')개"
