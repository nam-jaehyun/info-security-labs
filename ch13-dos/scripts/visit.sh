#!/bin/bash
# 고객처럼 다섯 번 접속해 성공한 횟수를 센다. 한 번에 2초까지 기다린다
ok=0; for i in 1 2 3 4 5; do curl -s -m 2 http://172.16.10.10/ >/dev/null && ok=$((ok+1)); done; echo "성공 $ok / 5"
