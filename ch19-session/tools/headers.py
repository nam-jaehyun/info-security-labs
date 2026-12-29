"""usage: headers.py old [new]   사이트마다 보안 헤더와 쿠키 속성이 있는지 표로 보여 준다."""
import ssl, sys, urllib.request
sites = sys.argv[1:]
ctx = ssl._create_unverified_context()    # 실습용 인증서라 검증을 끈다
res = [urllib.request.urlopen(f'https://{s}.example.com/', context=ctx).headers for s in sites]
row = lambda name, cells: print(f'{name:<27}' + '  '.join(cells))
row('', [f'{s:<4}' for s in sites])
for h in ('Strict-Transport-Security', 'Content-Security-Policy', 'X-Content-Type-Options', 'Referrer-Policy'):
    row(h, ['있음' if r[h] else '없음' for r in res])
for a in ('Secure', 'HttpOnly', 'SameSite'):
    row(f'Set-Cookie: {a}', ['있음' if a in r['Set-Cookie'] else '없음' for r in res])
for s, r in zip(sites, res):
    print(f"{s} Server: {r['Server']}")
