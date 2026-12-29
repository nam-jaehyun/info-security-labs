#!/bin/bash
# usage: ./protcheck.sh <실행 파일>...   컴파일러와 링커가 넣은 보호 기법을 확인한다
command -v readelf >/dev/null || { echo 'readelf가 없다. build-essential을 설치한다' >&2; exit 1; }
fmt='%-13s %-7s %-4s %-4s %s\n'; printf "$fmt" file canary NX PIE RELRO
for f in "$@"; do
    c=no; readelf -sW "$f" | grep -q __stack_chk_fail && c=yes
    n=no; readelf -lW "$f" | grep GNU_STACK | grep -qv RWE && n=yes
    p=no; readelf -hW "$f" | grep -q DYN && p=yes
    r=none; readelf -lW "$f" | grep -q GNU_RELRO && r=partial && readelf -dW "$f" | grep -q NOW && r=full
    printf "$fmt" "$(basename "$f")" $c $n $p $r
done
