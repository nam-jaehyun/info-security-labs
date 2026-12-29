#!/bin/bash
# usage: run.sh <설정 이름>   zones와 conf를 작업 폴더로 복사하고 named를 앞에서 실행한다
mkdir -p /var/cache/bind/z && cp /zones/* /var/cache/bind/z/ && chown -R bind:bind /var/cache/bind
cp "/conf/$1.conf" /etc/bind/named.conf
exec named -g -u bind -c /etc/bind/named.conf
