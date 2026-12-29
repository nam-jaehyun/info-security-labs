#!/bin/bash
# usage: ./jar.sh old|new   client에 저장된 그 사이트의 세션 ID를 보여 준다
docker compose exec -T client awk -v h="$1.example.com" 'index($1, h) {print $7}' /tmp/jar </dev/null
