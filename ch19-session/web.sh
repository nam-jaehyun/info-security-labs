#!/bin/bash
# usage: ./web.sh <curl 인자>...   client에서 curl을 실행한다. 쿠키는 client의 /tmp/jar에 쌓인다
docker compose exec -T client curl -sk -b /tmp/jar -c /tmp/jar "$@" </dev/null
