"""usage: mail.py sign|check <보낸 서버의 IP> <파일>   메일을 서명하거나 SPF·DKIM·DMARC를 확인한다.
받는 서버가 하는 확인을 순서대로 보여 주는 실습용 프로그램이다. DNS는 실습 네트워크의 ns1에만 질의한다. 스팸 검사는 하지 않는다."""
import email, email.utils, re, subprocess, sys
import dkim
NS = '172.16.10.53'


def txt(name, timeout=5):
    n = name.decode() if isinstance(name, bytes) else name
    o = subprocess.run(['dig', '+short', '@' + NS, 'TXT', n], capture_output=True, text=True).stdout.strip()
    return re.sub(r'"\s*"', '', o).strip('"').encode() or None


def spf(ip, domain):
    r = (txt(domain) or b'').decode()
    ips = re.findall(r'ip4:(\S+)', r)
    return ('pass' if ip in ips else 'none' if not r else 'fail' if '-all' in r else 'neutral'), r


mode, ip, path = sys.argv[1], sys.argv[2], sys.argv[3]
raw = open(path, 'rb').read()
if mode == 'sign':
    sig = dkim.sign(raw, b'mail2027', b'market.example.com', open('/keys/dkim.key', 'rb').read(), include_headers=[b'from', b'subject'])
    sys.stdout.buffer.write(sig + raw); sys.exit()
m = email.message_from_bytes(raw)
frm = email.utils.parseaddr(m['From'])[1].split('@')[1]
env = email.utils.parseaddr(m['Return-Path'] or m['From'])[1].split('@')[1]
s, _ = spf(ip, env)
try:
    k = 'none' if not m['DKIM-Signature'] else 'pass' if dkim.verify(raw, dnsfunc=txt) else 'fail'
except dkim.DKIMException as e:
    k = 'fail'
dd = re.search(r'\bd=([\w.-]+)', m['DKIM-Signature'] or '')
al_s, al_k = env == frm, bool(dd) and dd.group(1) == frm
pol = re.search(r'p=(\w+)', (txt('_dmarc.' + frm) or b'').decode())
ok = (s == 'pass' and al_s) or (k == 'pass' and al_k)
print(f'SPF   {s:<8} 보낸 IP {ip}, 봉투 도메인 {env}')
print(f'DKIM  {k:<8} 서명 도메인 {dd.group(1) if dd else "-"}')
print(f'DMARC {"pass" if ok else "fail":<8} From 도메인 {frm} → {"통과, 스팸 검사로" if ok else "정책 " + (pol.group(1) if pol else "none")}')
