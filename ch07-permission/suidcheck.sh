#!/bin/bash
# SetUID·SetGID 파일 목록을 기준 목록과 비교한다.
# usage: sudo ./suidcheck.sh save | check
BASE=./suid-baseline.txt
list() { find / -xdev -type f \( -perm -4000 -o -perm -2000 \) -printf '%m %u:%g %p\n' 2>/dev/null | sort -k3; }
case "$1" in
  save)  list > "$BASE"; echo "기준 목록 저장: $(wc -l < "$BASE")개" ;;
  check) [ -f "$BASE" ] || { echo "기준 목록이 없다. 먼저 save를 실행한다"; exit 1; }
         # < 는 기준에만 있는 줄, > 는 지금만 있는 줄이다
         if diff "$BASE" <(list) | grep '^[<>]'; then echo "기준과 다른 파일이 있다"; else echo "기준과 같다"; fi ;;
  *)     echo "usage: sudo ./suidcheck.sh save | check"; exit 1 ;;
esac
