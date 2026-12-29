"""사전 공격: 솔트 없이 저장한 SHA-256 해시를 단어 목록과 비교한다.
usage: python3 crack.py leaked.txt words.txt"""
import hashlib, sys

table = {}
for w in open(sys.argv[2], encoding='utf-8').read().split():
    table[hashlib.sha256(w.encode()).hexdigest()] = w      # 미리 계산해 둔 해시 → 단어
print(f'단어 {len(table)}개의 해시를 미리 계산했다')
for line in open(sys.argv[1], encoding='utf-8'):
    if line.startswith('#') or ':' not in line:
        continue
    user, h = line.strip().split(':')
    print(f'{user}: {table.get(h, "(찾지 못함)")}')
