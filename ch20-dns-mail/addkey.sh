#!/bin/bash
# DKIM 키 쌍을 만들고(이미 있으면 그대로 쓰고) 공개 키를 영역 파일에 넣는다. 일련번호를 올려야 보조 서버가 새 내용을 받아 간다
KEY=$(docker compose exec -T client /tools/dkimkey.sh </dev/null)
[ -n "$KEY" ] || { echo "client가 실행 중인지 확인한다"; exit 1; }
sed -i "s|^\(mail2027._domainkey IN TXT\).*|\1 \"$KEY\"|; s/2027011501/2027011502/" zones/market.zone
docker compose restart ns1 >/dev/null 2>&1 && sleep 2 && echo "공개 키를 올렸다"
