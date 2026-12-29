"""KDC 로그(/var/log/krb5kdc.log)를 한 줄씩 줄여 보여 준다.
usage: python3 kdclog.py [보여 줄 줄 수]   (~/ch06에서 실행)"""
import re, subprocess, sys

out = subprocess.run(['docker', 'compose', 'exec', '-T', 'kdc', 'cat', '/var/log/krb5kdc.log'],
                     capture_output=True, text=True).stdout
pat = re.compile(r'^\w+ +\d+ (\S+) .*?: (AS_REQ|TGS_REQ) .*?(\d+\.\d+\.\d+\.\d+): (\w+): .*?(\S+?)@\S+ for (\S+?)@')
rows = []
for line in out.splitlines():
    m = pat.search(line)
    if m:
        t, kind, ip, result, who, svc = m.groups()
        rows.append(f'{t}  {kind:<7}  {ip}  {result:<15}  {who} → {svc}')
n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
print('\n'.join(rows[-n:]))
