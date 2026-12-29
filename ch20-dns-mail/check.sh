#!/bin/bash
# usage: ./check.sh notice|signed|changed   198.51.100.9에서 온 메일을 확인하고 결과를 한 줄로 보여 준다
case "$1" in
    notice)  F=/tools/notice.eml ;;
    signed)  F=/tmp/signed.eml ;;
    changed) F=/tmp/changed.eml; docker compose exec -T client bash -c 'sed s/0042/0043/ /tmp/signed.eml > /tmp/changed.eml' </dev/null ;;
esac
docker compose exec -T client python3 /tools/mail.py check 198.51.100.9 $F </dev/null | awk '{printf "%s %s  ", $1, $2} END {print ""}'
