"""speedmd.py <folder of all runs> <out.md>: writes SPEED.md; every number comes from the result files"""
import sys, subprocess, re, glob, os
sys.path.insert(0, '/tmp/claude-0/s/686048721286/scratchpad/scripts61')
import evid
S = '/tmp/claude-0/s/686048721286/scratchpad/'; allf, out = sys.argv[1:3]
OLD = dict(title=(7.4, 7.7), settings=(8.2, 8.8), home=(8.5, 12.1), walk=(8.4, 12.5), phone=(10.8, 14.8), night=(7.9, 11.0), street=(4.2, 6.3), balcony=(2.8, 3.7), switch=(2.5, 5.1), ride=(6.8, 31.0), battle=(1.7, 2.9), spring=(3.7, 6.0), story0=(7.8, 78.6), chat=(3.3, 9.2))
NAME = [('title', 'Title'), ('settings', 'Settings'), ('home', 'Home, by day'), ('walk', 'Walking at home'), ('night', 'Home, evening'), ('midnight', 'Home, midnight'), ('phone', 'Phone'), ('street', 'Night street'), ('balcony', 'Balcony'), ('switch', 'Going out'), ('ride', 'Delivery ride'), ('battle', 'Battle'), ('spring', 'Hot spring'), ('story0', 'Story'), ('chat', 'Chat')]
ZOOM = [('z_home', 'Zooming at home'), ('z_street', 'Zooming in the street'), ('z_balcony', 'Zooming on the balcony'), ('z_spring', 'Zooming at the hot spring')]
R = {n: evid.row(n) for n, _ in NAME}
for n, _ in ZOOM: R[n] = evid.row(n, '.f', n + '.f')
def table():
    t = ['| Place | Processor | with Sony\'s library | Graphics chip | at the highest price | Draws |', '|---|--:|--:|--:|--:|--:|']
    for n, l in NAME + ZOOM:
        r = R[n]; t.append('| %s | %.1f (%.1f) | %.1f (%.1f) | %.1f (%.1f) | %.1f (%.1f) | %d |' % (l, r['cpu'], r['cpumax'], r['full'], r['fullmax'], r['chip'], r['chipmax'], r['slow'], r['slowmax'], r['draws']))
    return '\n'.join(t)
def before(): return '\n'.join(['| Place | Before | Now |', '|---|--:|--:|'] + ['| %s | %.1f (%.1f) | %.1f (%.1f) |' % (l, *OLD[n], R[n]['cpu'], R[n]['cpumax']) for n, l in NAME if n in OLD])
q = subprocess.run([sys.executable, '-I', S + 'scripts61/queue2.py', allf, '10,12.7,14.7'], capture_output=True, text=True).stdout; print(q)
g = lambda p, i=1: re.search(p, q)[i]
total, runs, hidden = int(g(r'^(\d+) pictures in (\d+) runs')), int(g(r'^(\d+) pictures in (\d+) runs', 2)), int(g(r'(\d+) of them black'))
avg, slow = g(r'visible: average ([\d.]+)'), g(r'visible: average [\d.]+ ms, slowest ([\d.]+)'); lavg, lslow = g(r'library: average ([\d.]+)'), g(r'library: average [\d.]+ ms, slowest ([\d.]+)'); over = int(g(r'over 16\.67: (\d+)'))
miss = {m[1]: int(m[2]) for m in re.finditer(r'graphics chip ([\d.]+) ms for every picture: (\d+) refreshes', q)}
dist = [(int(m[1]), int(m[2]), float(m[3])) for m in re.finditer(r'(\d+)-(\d+) ms ([\d.]+) %', q)]
top = max(max(R[n]['slowmax'], R[n]['fullmax']) for n in R); n0 = f'{total:,}'
M = dict(total=n0, runs=runs, visible=f'{total - hidden:,}', avg=avg, slow=slow, lavg=lavg, lslow=lslow, over=over, m10=miss['10.0'], m12=miss['12.7'], m14=miss['14.7'], table=table(), before=before(), top='%.1f' % top, under8='%.1f' % sum(p for a, b, p in dist if b <= 8), under12='%.1f' % sum(p for a, b, p in dist if b <= 12))
s = open(S + 'scripts61/speed_template.md', encoding='utf-8').read()
for k, v in M.items(): s = s.replace('{%s}' % k, str(v))
left = re.findall(r'\{[a-z0-9]+\}', s); print('left over:', left); open(out, 'w', encoding='utf-8').write(s)
