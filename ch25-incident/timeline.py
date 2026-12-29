"""시간 표기가 다른 증거 로그 세 개를 한국 시간으로 맞춰 하나의 타임라인으로 합친다.
usage: python3 timeline.py <증거 폴더> [시작 HH:MM] [끝 HH:MM]"""
import csv, os, sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))


def size(n):
    return f'{n / 1048576:.1f}MiB' if n >= 1048576 else f'{n / 1024:.1f}KiB'


d = sys.argv[1]; lo = sys.argv[2] if len(sys.argv) > 2 else '00:00'; hi = sys.argv[3] if len(sys.argv) > 3 else '23:59'
ev = []
for line in open(os.path.join(d, 'auth.log'), encoding='utf-8'):
    t, _, msg = line.rstrip().split(' ', 2)
    ev.append((datetime.fromisoformat(t), 'auth', msg.split(': ', 1)[1].split(' port')[0]))
for line in open(os.path.join(d, 'audit.txt'), encoding='utf-8'):
    t, rest = line.rstrip().split(' ', 1)
    f = dict(x.split('=', 1) for x in rest.split())
    ev.append((datetime.fromisoformat(t.replace('Z', '+00:00')), 'audit',
               f"{f['auid']} {os.path.basename(f['exe'])} {f['name']} ({'성공' if f['success'] == 'yes' else '실패'})"))
for r in csv.DictReader(open(os.path.join(d, 'firewall.csv'), encoding='utf-8')):
    ev.append((datetime.fromtimestamp(int(r['epoch']), KST), 'fw',
               f"{r['src']} → {r['dst']}:{r['dport']} {size(int(r['bytes']))}"))
for t, src, msg in sorted(ev):
    k = t.astimezone(KST)
    if lo <= k.strftime('%H:%M') <= hi:
        print(k.strftime('%m-%d %H:%M:%S'), f'{src:<6}', msg)
