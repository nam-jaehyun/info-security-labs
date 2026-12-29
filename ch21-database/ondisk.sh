#!/bin/bash
# usage: ./ondisk.sh <테이블> <문자열>   DB를 거치지 않고 데이터 파일에서 문자열을 찾는다
./q.sh root "FLUSH TABLES $1 FOR EXPORT" >/dev/null
echo "$1.ibd에서 $2: $(docker compose exec -T db grep -ac "$2" /var/lib/mysql/market/$1.ibd </dev/null)줄"
