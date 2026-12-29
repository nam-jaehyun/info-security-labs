#!/bin/bash
# usage: ./ids.sh <규칙 파일> <visit.py 인자>...   센서를 켜고 요청을 보낸 뒤 경보를 보여 준다
mkdir -p logs
R=$1; shift
S="docker compose exec -T sensor bash -c"
$S 'rm -f /tmp/alert_fast.txt' < /dev/null
$S "snort -q -k none -c \$CONF -R rules/$R -i eth0 -l /tmp --lua 'alert_fast = { file = true }'" < /dev/null > logs/snort.log 2>&1 &
for i in $(seq 40); do   # 센서가 패킷을 받기 시작할 때까지 기다린다
  [ -z "$(jobs -r)" ] && break   # 규칙이 틀리면 센서가 바로 끝난다
  [ "$($S 'wc -l < /proc/net/packet' < /dev/null)" -gt 1 ] && break; sleep 0.5
done; sleep 1
if [ -z "$(jobs -r)" ]; then echo "--- 센서가 시작하지 못했다"; grep ERROR logs/snort.log; exit 1; fi
docker compose exec -T client python3 /app/visit.py "$@" < /dev/null
sleep 1.5; $S 'pkill -INT snort' < /dev/null
docker compose exec -T client python3 /app/visit.py / < /dev/null > /dev/null   # 남은 패킷을 마저 처리하게 한다
sleep 1.5; $S 'pkill -KILL snort' < /dev/null; wait 2> /dev/null
$S 'cat /tmp/alert_fast.txt 2> /dev/null' < /dev/null | sed -E 's/^[^ ]+ //; s/\[\*\*\] //g; s/\[Priority: 0\] //' > logs/alerts.txt
echo "--- 경보 $(wc -l < logs/alerts.txt)건"; cat logs/alerts.txt
