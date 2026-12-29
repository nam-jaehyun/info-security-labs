"""작은 소수로 보는 RSA. 실제 키는 2048비트 이상이고 패딩(OAEP)을 함께 쓴다.
usage: python3 rsa_small.py <메시지 숫자>
"""
import sys
from math import gcd

p, q, e = 17, 23, 3
n, phi = p * q, (p - 1) * (q - 1)
assert gcd(e, phi) == 1
d = pow(e, -1, phi)
m = int(sys.argv[1]) if len(sys.argv) > 1 else 120
print(f'p={p}, q={q}, n=p*q={n}, phi=(p-1)(q-1)={phi}')
print(f'공개 키 (e={e}, n={n}), 개인 키 d={d}  (e*d mod phi = {e * d % phi})')
c = pow(m, e, n)
print(f'암호화: c = m^e mod n = {m}^{e} mod {n} = {c}')
print(f'복호화: m = c^d mod n = {c}^{d} mod {n} = {pow(c, d, n)}')
