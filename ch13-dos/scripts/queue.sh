#!/bin/bash
# 웹 서버에서 응답을 기다리는 반쯤 열린 연결(SYN-RECV)의 수와 SYN 쿠키 상태를 본다
echo "SYN-RECV $(ss -Htn state syn-recv | wc -l)개, SYN 쿠키 $(sysctl -n net.ipv4.tcp_syncookies)"
nstat -az TcpExtSyncookiesSent TcpExtSyncookiesRecv | awk 'NR>1 {sub("TcpExtSyncookies","  쿠키 ",$1); print $1, $2}'
