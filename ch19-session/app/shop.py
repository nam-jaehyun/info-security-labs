"""usage: shop.py old|new   세션을 다루는 작은 쇼핑몰. old는 고치기 전, new는 고친 뒤의 동작이다."""
import http.cookies, http.server, itertools, secrets, sys, time
NEW = sys.argv[1] == 'new'
NAME = '__Host-SID' if NEW else 'SID'
ATTR = '; Path=/; Secure; HttpOnly; SameSite=Lax' if NEW else '; Path=/'
IDLE = 20 if NEW else None                # 실습용으로 20초. 실제로는 10~30분
seq = itertools.count(101)
sessions = {}                             # 세션 ID → {user, seen}


def new_id():
    return secrets.token_urlsafe(24) if NEW else f's{next(seq):06d}'


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def handle_one(self):
        c = http.cookies.SimpleCookie(self.headers.get('Cookie', ''))
        sid = c[NAME].value if NAME in c else None
        s = sessions.get(sid); out = {}
        if s and IDLE and s['user'] and time.time() - s['seen'] > IDLE:
            del sessions[sid]; s = None
        if not s:
            sid = new_id(); s = sessions[sid] = {'user': None}; out['set'] = sid
        s['seen'] = time.time()
        code, body = 200, f"user: {s['user'] or 'guest'}"
        if self.path == '/login' and self.command == 'POST':
            n = int(self.headers.get('Content-Length', 0)); form = self.rfile.read(n).decode()
            if form == 'id=1001&pw=spring':
                if NEW:                   # 로그인하면 세션 ID를 새로 만든다
                    del sessions[sid]; sid = new_id(); s = sessions[sid] = {'seen': time.time()}; out['set'] = sid
                s['user'] = 'member 1001'; body = 'login ok'
            else:
                code, body = 401, 'login failed'
        elif self.path == '/logout' and self.command == 'POST':
            if NEW: del sessions[sid]     # 서버에서도 지운다
            out['set'] = ''; body = 'bye'
        self.send_response(code)
        if 'set' in out:
            self.send_header('Set-Cookie', f"{NAME}={out['set']}{ATTR}" + ('; Max-Age=0' if not out['set'] else ''))
        self.send_header('Content-Type', 'text/plain'); self.end_headers()
        self.wfile.write((body + '\n').encode())
    do_GET = do_POST = handle_one


http.server.ThreadingHTTPServer(('127.0.0.1', 8000), H).serve_forever()
