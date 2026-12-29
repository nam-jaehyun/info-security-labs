#!/bin/bash
# usage: scancheck.sh [기준]   최근 5분 동안 한 주소가 접속을 시도한 포트의 수를 세고, 기준(20개)을 넘으면 알린다
nft list set inet lab seen | grep -oE '[0-9.]+ \. [0-9]+' | awk -v m="${1:-20}" '{n[$1]++} END {for (i in n) print i, n[i] "개 포트", (n[i]>m ? "→ 스캔 의심" : "정상")}'
