"""web에 요청을 보내고 응답 코드를 출력한다.
usage: visit.py normal | <경로>... | login <횟수>"""
import http.client, sys

NORMAL = ['/', '/goods/1001', '/search?q=apple', '/search?q=admin-desk', '/cart']


def req(method, path, body=None):
    c = http.client.HTTPConnection('172.16.10.10', 80, timeout=3)
    c.request(method, path, body)
    r = c.getresponse(); r.read(); c.close()
    print(r.status, method, path)


a = sys.argv[1:]
if a == ['normal']:
    for p in NORMAL:
        req('GET', p)
elif a[0] == 'login':
    for i in range(int(a[1])):
        req('POST', '/login', 'id=member1001&pw=wrong')
else:
    for p in a:
        req('GET', p)
