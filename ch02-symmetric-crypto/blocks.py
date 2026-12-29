"""파일을 16바이트 블록으로 나눠, 서로 다른 블록이 몇 개인지 센다.
usage: python3 blocks.py <파일>...
"""
import sys

for p in sys.argv[1:]:
    data = open(p, 'rb').read()
    blks = [data[i:i + 16] for i in range(0, len(data) - len(data) % 16, 16)]
    print(f'{p}: 블록 {len(blks)}개, 서로 다른 블록 {len(set(blks))}개')
