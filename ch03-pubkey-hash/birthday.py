"""SHA-256 값의 앞 bits비트만 쓰는 '짧은 해시'에서 충돌이 나올 때까지 메시지를 만든다.
생일 문제에 따라 평균 약 1.25 × 2^(bits/2)번 만에 충돌이 나온다.
만드는 메시지가 정해져 있으므로 다시 실행해도 결과는 같다.
usage: python3 birthday.py <bits> [반복 횟수]
"""
import hashlib, sys

bits = int(sys.argv[1])
rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 1
total = 0
for r in range(rounds):
    seen = {}
    i = 0
    while True:
        msg = f'order-{r}-{i}'.encode()
        h = int.from_bytes(hashlib.sha256(msg).digest(), 'big') >> (256 - bits)
        if h in seen:
            break
        seen[h] = msg
        i += 1
    total += i + 1
    if rounds == 1:
        print(f'{i + 1}번째 메시지에서 충돌: {seen[h].decode()}, {msg.decode()} → 앞 {bits}비트 {h:0{bits // 4}x}')
avg = '평균 ' if rounds > 1 else ''
print(f'{bits}비트: {avg}{total / rounds:,.0f}번 (예상 1.25 × 2^{bits // 2} = {1.25 * 2 ** (bits // 2):,.0f}번)')
