#!/bin/bash
# usage: ./audit.sh <계정>   감사 로그에서 그 계정의 기록을 보여 준다 (시각, 계정, 주소, 동작, 대상, 결과 코드)
docker compose exec -T db cat /var/lib/mysql/server_audit.log </dev/null \
    | awk -F, -v u="$1" '$3==u && $7!="DISCONNECT" {o=""; for(i=9;i<=NF;i++) o=o (i>9?",":"") $i; print $1, $3, $4, $7, o}'
