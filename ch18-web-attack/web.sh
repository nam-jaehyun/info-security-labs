#!/bin/bash
# usage: ./web.sh old|new <경로> [curl 인자]...   client에서 실습 사이트에 요청한다. 쿠키는 사이트마다 따로 저장된다
S=$1; U=$2; shift 2
docker compose exec -T client curl -s -b /tmp/$S.jar -c /tmp/$S.jar "http://$S.example.com$U" "$@" </dev/null
