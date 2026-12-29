#!/bin/bash
# usage: ./q.sh <계정> "<SQL>"   실습용 비밀번호로 접속해 SQL을 실행한다. 계정 뒤에 파일을 주면 그 파일을 실행한다
declare -A PW=([root]='Root#2027' [web_old]='Old#2027' [web]='Web#2027' [cs1]='Cs#2027' [stat]='Stat#2027')
H=172.16.10.20; [ "$1" = root ] && H=localhost
if [ -f "$2" ]; then docker compose exec -T -e MYSQL_PWD="${PW[$1]}" db mariadb -u"$1" -h$H < "$2"
else docker compose exec -T -e MYSQL_PWD="${PW[$1]}" db mariadb -u"$1" -h$H -t market -e "$2" </dev/null 2>&1 \
         | sed '/^--------------$/,/^$/d'; fi
