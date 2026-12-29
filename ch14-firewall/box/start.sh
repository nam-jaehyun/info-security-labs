#!/bin/bash
# usage: start.sh <기본 경로로 쓸 방화벽 주소> <열어 둘 포트>...
ip route replace default via "$1"; shift
exec python3 -u /serve.py "$@"
