"""usage: shop.py old|new   일부러 취약하게 만든 쇼핑몰(old)과 고친 쇼핑몰(new). 실습용이며 VM 밖에 띄우지 않는다."""
import html, http.cookies, http.server, os, secrets, sqlite3, sys, urllib.parse
NEW = sys.argv[1] == 'new'
db = sqlite3.connect(':memory:', check_same_thread=False)
db.executescript('''
CREATE TABLE members (id INTEGER, name TEXT, pw TEXT, address TEXT);
INSERT INTO members VALUES (1001,'hana','spring','Seoul 1'),(1002,'duri','summer','Busan 2');
CREATE TABLE goods (name TEXT, price INTEGER);
INSERT INTO goods VALUES ('apple',12000),('pear',27000),('rice',52000);
CREATE TABLE reviews (body TEXT);
''')
SECRET = {}                                      # 회원마다 다른 CSRF 토큰


def login(name, pw):
    if NEW:                                      # SQL문과 값을 따로 전달한다
        return db.execute('SELECT id FROM members WHERE name=? AND pw=?', (name, pw)).fetchone()
    sql = f"SELECT id FROM members WHERE name='{name}' AND pw='{pw}'"      # 입력을 SQL문에 이어 붙인다 (취약점)
    print('SQL:', sql); return db.execute(sql).fetchone()


def search(q):
    if NEW:
        return db.execute('SELECT name, price FROM goods WHERE name LIKE ?', (f'%{q}%',)).fetchall()
    return db.execute(f"SELECT name, price FROM goods WHERE name LIKE '%{q}%'").fetchall()


def review_page():
    esc = html.escape if NEW else (lambda t: t)  # 출력할 때 HTML 특수 문자를 인코딩한다
    return '\n'.join(f'<li>{esc(b)}</li>' for (b,) in db.execute('SELECT body FROM reviews')) or '(없음)'


def read_file(name):
    path = os.path.join('/files', name)
    if NEW and not os.path.realpath(path).startswith('/files/'):           # 허용한 폴더 밖이면 거부
        return 403, '허용하지 않은 경로'
    try: return 200, open(path).read().rstrip()
    except OSError: return 404, '파일 없음'


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def handle_one(self):
        u = urllib.parse.urlparse(self.path); q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        n = int(self.headers.get('Content-Length', 0)); f = {k: v[0] for k, v in urllib.parse.parse_qs(self.rfile.read(n).decode()).items()}
        c = http.cookies.SimpleCookie(self.headers.get('Cookie', '')); uid = c['UID'].value if 'UID' in c else None
        code, body, cookie = 200, '', None
        try:
            if u.path == '/login':
                r = login(f.get('name', ''), f.get('pw', ''))
                if r: body = f'login ok: member {r[0]}'; cookie = str(r[0]); SECRET[cookie] = secrets.token_hex(8)
                else: code, body = 401, 'login failed'
            elif u.path == '/search': body = '\n'.join(f'{a} {b}' for a, b in search(q.get('q', ''))) or '결과 없음'
            elif u.path == '/review':
                if self.command == 'POST': db.execute('INSERT INTO reviews VALUES (?)', (f.get('body', ''),)); body = '저장됨'
                else: body = review_page()
            elif u.path == '/file': code, body = read_file(q.get('name', ''))
            elif u.path == '/form': body = f"csrf={SECRET.get(uid, '-')}" if NEW else '(토큰 없음)'
            elif u.path == '/address' and self.command == 'POST':
                if not uid: code, body = 401, 'login first'
                elif NEW and (uid not in SECRET or f.get('csrf') != SECRET[uid]): code, body = 403, 'csrf token error'
                else: db.execute('UPDATE members SET address=? WHERE id=?', (f.get('to', ''), uid)); body = 'changed'
            elif u.path == '/me':
                r = db.execute('SELECT name, address FROM members WHERE id=?', (uid,)).fetchone(); body = f'{r[0]}, {r[1]}' if r else 'guest'
            else: body = 'haneul market'
        except sqlite3.Error as e:               # new는 자세한 오류를 보여 주지 않는다
            code, body = 500, '오류가 발생했습니다' if NEW else f'SQL error: {e}'
        self.send_response(code)
        if cookie: self.send_header('Set-Cookie', f'UID={cookie}; Path=/')
        if NEW: self.send_header('Content-Security-Policy', "default-src 'self'")
        self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers(); self.wfile.write((body + '\n').encode())
    do_GET = do_POST = handle_one


http.server.HTTPServer(('', 80), H).serve_forever()
