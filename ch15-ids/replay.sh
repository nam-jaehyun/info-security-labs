#!/bin/bash
# usage: ./replay.sh <규칙 파일> <pcap 파일>   저장해 둔 패킷을 차단 모드(-Q)로 다시 검사한다
mkdir -p logs
docker compose exec -T sensor bash -c "snort -k none -Q --daq dump --daq-var load-mode=read-file --daq-var output=none \
  -c \$CONF -R rules/$1 -r samples/$2 -A alert_fast" < /dev/null > logs/replay.out 2>&1
grep '\[\*\*\]' logs/replay.out | sed -E 's/^[^ ]+ //; s/\[Priority: 0\] //'
sed -n '/^daq/,/^---/p' logs/replay.out | grep -v -e '---'
