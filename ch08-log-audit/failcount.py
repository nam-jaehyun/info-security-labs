"""SSH 인증 로그에서 실패를 주소별로 세고, 실패가 많은 주소가 그 뒤에 로그인에 성공했는지 확인한다.
usage: python3 failcount.py <로그 파일> [기준 횟수]"""
import re, sys
from collections import Counter, defaultdict

limit = int(sys.argv[2]) if len(sys.argv) > 2 else 5
fail, users, ok = Counter(), defaultdict(set), defaultdict(list)   # 실패 횟수, 시도한 계정, 로그인 성공
for line in open(sys.argv[1], encoding='utf-8'):
    m = re.search(r'Failed password for (?:invalid user )?(\S+) from (\S+)', line)
    if m:
        fail[m[2]] += 1
        users[m[2]].add(m[1])
    m = re.search(r'^(\S+) .*Accepted \S+ for (\S+) from (\S+)', line)
    if m and fail[m[3]] >= limit:   # 기준만큼 실패한 뒤의 성공만 모은다
        ok[m[3]].append((m[1][11:19], m[2]))

print(f'{"주소":<16}{"실패":>4}{"계정 수":>6}  판정')
for ip, n in fail.most_common():
    note = '기준 이하'
    if n >= limit:
        note = '반복 실패'
        if ok[ip]:
            note += ', 이후 로그인 성공: ' + ', '.join(f'{u} ({t})' for t, u in ok[ip])
    print(f'{ip:<18}{n:>4}{len(users[ip]):>8}  {note}')
