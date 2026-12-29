"""하늘마켓 로고 비슷한 단순한 그림을 PPM(P6) 파일로 만든다. 같은 색이 넓게 이어지는 그림이다.
본문(픽셀) 크기는 256 x 128 x 3 = 98,304바이트로 16의 배수다.
usage: python3 make_logo.py logo.ppm
"""
import sys

W, H = 256, 128
WHITE, BLUE, GREEN = (255, 255, 255), (10, 85, 156), (21, 128, 61)
px = bytearray()
for y in range(H):
    for x in range(W):
        c = WHITE
        if (x - 64) ** 2 + (y - 64) ** 2 < 44 ** 2:      # 왼쪽 원 (꽃)
            c = BLUE
        if 40 <= y < 88 and 140 <= x < 236 and ((y - 40) // 16 + (x - 140) // 16) % 2 == 0:
            c = GREEN                                     # 오른쪽 바둑판 (상자)
        px += bytes(c)
with open(sys.argv[1], 'wb') as f:
    f.write(b'P6\n256 128\n255\n' + px)
print(f'{sys.argv[1]}: 헤더 15바이트 + 픽셀 {len(px)}바이트')
