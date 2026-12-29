"""하늘마켓 실습용 웹 서버 (1강). 일부러 HTTP 평문으로 로그인을 받는다. 실습 네트워크 밖에서 쓰지 않는다."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
import os

USERS = {'admin': 'spring2026!'}
FORM = '<h1>하늘마켓 관리자</h1><form method="post" action="/login">' \
       '<input name="id"><input name="pw" type="password"><button>로그인</button></form>\n'


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype='text/html; charset=utf-8'):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == '/':
            return self.send(200, FORM)
        if self.path.startswith('/files/'):
            path = os.path.join('files', os.path.basename(self.path))
            if os.path.isfile(path):
                return self.send(200, open(path, 'rb').read(), 'text/plain; charset=utf-8')
        self.send(404, 'not found\n')

    def do_POST(self):
        if self.path != '/login':
            return self.send(404, 'not found\n')
        body = self.rfile.read(int(self.headers.get('Content-Length', 0))).decode()
        q = parse_qs(body)
        ok = USERS.get(q.get('id', [''])[0]) == q.get('pw', [''])[0]
        self.send(200 if ok else 401, 'login ok\n' if ok else 'login failed\n')


HTTPServer(('0.0.0.0', 80), Handler).serve_forever()
