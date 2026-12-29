#!/bin/bash
# usage: validate.sh <이름>   미리 받아 둔 공개 키(/keys/anchor)로 DNS 응답의 서명을 확인한다. 처음 실행하면 키를 받아 둔다
if [ ! -s /keys/anchor ]; then
    K=$(dig +short @172.16.10.53 DNSKEY market.example.com | head -1); set -- "$1" $K
    [ -n "$K" ] && echo "trust-anchors { market.example.com. static-key $2 $3 $4 \"$5$6\"; };" > /keys/anchor
fi
delv @172.16.10.53 -a /keys/anchor +root=market.example.com "$1" A 2>&1 | grep -v '^$' | cut -c1-90
