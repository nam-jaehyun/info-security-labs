#!/bin/bash
# loader가 web의 80번에 SYN 100개를 보내고, 돌아오는 SYN+ACK는 무시한다. 개수와 대상은 고정되어 있다
docker compose exec -T loader bash -c '
  nft "add table inet lab; add chain inet lab in { type filter hook input priority 0; }; flush chain inet lab in; add rule inet lab in ip saddr 172.16.10.10 tcp sport 80 drop"
  hping3 -S -p 80 -c 100 -i u20000 172.16.10.10 >/dev/null 2>&1' </dev/null
echo "web에 SYN 100개를 보내고 응답은 무시했다"
