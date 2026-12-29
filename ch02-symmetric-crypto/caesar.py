"""시저 암호: 알파벳을 key만큼 밀어 쓴다. crack은 가능한 키 25개를 모두 시도한다.
usage: python3 caesar.py enc <key> "<평문>"
       python3 caesar.py dec <key> "<암호문>"
       python3 caesar.py crack "<암호문>"
"""
import sys


def shift(text, key):
    out = []
    for ch in text:
        if 'A' <= ch <= 'Z':
            out.append(chr((ord(ch) - 65 + key) % 26 + 65))
        else:
            out.append(ch)
    return ''.join(out)


mode = sys.argv[1]
if mode == 'enc':
    print(shift(sys.argv[3].upper(), int(sys.argv[2])))
elif mode == 'dec':
    print(shift(sys.argv[3].upper(), -int(sys.argv[2])))
elif mode == 'crack':
    for k in range(1, 26):
        print(f'key {k:2d}: {shift(sys.argv[2].upper(), -k)}')
