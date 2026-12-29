"""작은 수로 보는 Diffie-Hellman 키 교환. 실제로는 2048비트 이상의 소수나 타원 곡선(X25519)을 쓴다.
usage: python3 dh_small.py [p g a b]
"""
import sys

p, g, a, b = (int(x) for x in sys.argv[1:5]) if len(sys.argv) == 5 else (23, 5, 6, 15)
A = pow(g, a, p)          # 하늘마켓이 보내는 값
B = pow(g, b, p)          # PG사가 보내는 값
print(f'공개 값: p={p}, g={g}')
print(f'하늘마켓: 비밀 a={a}, 보내는 값 A = g^a mod p = {A}')
print(f'PG사:     비밀 b={b}, 보내는 값 B = g^b mod p = {B}')
print(f'하늘마켓이 계산: B^a mod p = {pow(B, a, p)}')
print(f'PG사가 계산:     A^b mod p = {pow(A, b, p)}')
