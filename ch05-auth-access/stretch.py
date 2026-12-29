"""키 스트레칭 비교: 해시 방식마다 비밀번호 후보를 1초에 몇 개 계산하는지 잰다.
CPU 속도는 순간마다 달라지므로 세 방식을 번갈아 다섯 번 재고, 가장 빠른 값을 쓴다 (약 8초).
usage: python3 stretch.py"""
import hashlib, os, time

SALT = os.urandom(16)
METHODS = [  # 이름, 해시 함수, 한 번 재는 시간(초)
    ('SHA-256 (솔트 없음)', lambda p: hashlib.sha256(p).digest(), 0.3),
    ('SHA-256 + 솔트', lambda p: hashlib.sha256(SALT + p).digest(), 0.3),
    ('PBKDF2-SHA256 600,000회', lambda p: hashlib.pbkdf2_hmac('sha256', p, SALT, 600_000), 1.0),
]


def rate(fn, seconds):
    n, t0 = 0, time.perf_counter()
    while time.perf_counter() - t0 < seconds:
        fn(b'candidate%d' % n)
        n += 1
    return n / (time.perf_counter() - t0)


best = [0.0] * len(METHODS)
for _ in range(5):
    for i, (_name, fn, seconds) in enumerate(METHODS):
        best[i] = max(best[i], rate(fn, seconds))
for (name, _fn, _s), per in zip(METHODS, best):
    print(f'{per:>13,.1f}개/초  {name}')
print(f'PBKDF2는 SHA-256보다 약 {best[0] / best[2]:,.0f}배 느리다')
