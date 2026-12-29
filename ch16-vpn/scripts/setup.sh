#!/bin/bash
# usage: setup.sh <내 터널 주소> <상대 공개 키> <AllowedIPs> [상대 주소:포트]
# /etc/wireguard/wg0.conf를 만들고 터널을 올린다. 개인 키는 이미 만들어 둔 /etc/wireguard/key를 쓴다
umask 077
{ echo "[Interface]"
  echo "Address = $1"
  [ -z "$4" ] && echo "ListenPort = 51820"
  echo "PrivateKey = $(cat /etc/wireguard/key)"
  echo
  echo "[Peer]"
  echo "PublicKey = $2"
  echo "AllowedIPs = $3"
  if [ -n "$4" ]; then echo "Endpoint = $4"; echo "PersistentKeepalive = 25"; fi
} > /etc/wireguard/wg0.conf
wg-quick down wg0 >/dev/null 2>&1
wg-quick up wg0
