#!/bin/bash
# 출발지마다 목적지에 접속해 보고 결과를 표로 보여 준다.
t() { printf '%-8s → %-22s %s\n' "$1" "$2 ($3:$4)" "$(docker compose exec -T "$1" python3 /try.py "$3" "$4" < /dev/null)"; }
t outside web:80  172.16.10.10 80
t outside web:22  172.16.10.10 22
t outside db:3306 172.16.20.20 3306
t web     db:3306 172.16.20.20 3306
t web     pc:22   172.16.20.30 22
t pc      web:80  172.16.10.10 80
t pc      outside:80 203.0.113.50 80
