#!/bin/bash
# usage: ./tries.sh old|new   틀린 비밀번호로 열 번 연달아 로그인하고 응답 코드를 보여 준다
for i in $(seq 10); do ./web.sh -o /dev/null -w "%{http_code} " \
      -d "id=1001&pw=x" https://$1.example.com/login; done; echo
