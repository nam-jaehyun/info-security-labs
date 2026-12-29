#!/bin/bash
# ARP 테이블에서 MAC 주소 하나를 여러 IP가 함께 쓰는지 확인한다
ip -4 neigh | awk '$5 ~ /:/ {ip[$5]=ip[$5] " " $1; n[$5]++} END {for (m in n) if (n[m]>1) {print "경고: MAC " m " 하나를 IP " n[m] "개가 함께 쓴다:" ip[m]; w=1} if (!w) print "이상 없음"}'
