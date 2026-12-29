"""하늘마켓 흉내를 내는 작은 웹 서버. 로그인은 언제나 실패(401)한다."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class H(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def reply(self, code, body):
        b = body.encode()
        self.send_response(code)
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        self.reply(403 if self.path.lower().startswith('/admin') else 200, 'haneul market\n')

    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length', 0)))
        self.reply(401, 'login failed\n')

    def log_message(self, *a):
        pass


ThreadingHTTPServer(('', 80), H).serve_forever()
