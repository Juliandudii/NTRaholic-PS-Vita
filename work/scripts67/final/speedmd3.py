"""speedmd3.py <proof.json> <extra.json> <out.md>: writes SPEED.md; every number of the measurement comes from the result files, the sentences around them from speed_template3.md.
extra.json: headline, heavy, agree and the chip's count of everything (chiptotal, chipmaxall, tests, wait rows)"""
import sys, re, json, glob, os
S = '/tmp/claude-0/s/686048721286/scratchpad/'; sys.path.insert(0, S + 'scripts61'); import evid
J = json.load(open(sys.argv[1])); E = json.load(open(sys.argv[2])); out = sys.argv[3]; X = os.environ.get('SFX', '.y'); F = S + 'v2/68/'
OLD = dict(title=(7.4, 7.7), settings=(8.2, 8.8), home=(8.5, 12.1), walk=(8.4, 12.5), phone=(10.8, 14.8), night=(7.9, 11.0), street=(4.2, 6.3), balcony=(2.8, 3.7), switch=(2.5, 5.1), ride=(6.8, 31.0), battle=(1.7, 2.9), spring=(3.7, 6.0), story0=(7.8, 78.6), chat=(3.3, 9.2))
NAME = [('title', 'Title'), ('settings', 'Settings'), ('home', 'Home, by day'), ('walk', 'Walking at home'), ('night', 'Home, evening'), ('midnight', 'Home, midnight'), ('phone', 'Phone'), ('street', 'Night street'), ('balcony', 'Balcony'), ('switch', 'Going out'), ('ride', 'Delivery ride'), ('battle', 'Battle'), ('spring', 'Hot spring'), ('story0', 'First story'), ('chat', 'Chat')]
ZOOM = [('z_home', 'Zooming at home'), ('z_street', 'Zooming in the street'), ('z_balcony', 'Zooming on the balcony'), ('z_spring', 'Zooming at the hot spring')]
R = {n: evid.row(n, X) for n, _ in NAME}
for n, _ in ZOOM: R[n] = evid.row(n, X, n + X)
def seen(files):   # the pictures of these runs that can be seen: not behind black, not under the loading heart
    al = []
    for f in files:
        T = {}
        for l in open(f):
            if l[0] == 'F': a = l.split('\t'); T[int(a[1])] = int(a[2]) / 444e3
        bl = []; ld = set(); on = None; g = f[:-4] + '.log'
        for l in (open(g, errors='replace') if os.path.exists(g) else ()):
            k = re.search(r'\[load\] (\d+)', l); m = re.search(r'\[black\] (\d+) (\d)', l)
            if k: ld.add(int(k[1]) - 1)
            if m:
                if m[2] == '1': on = int(m[1])
                elif on is not None: bl.append((on, int(m[1]))); on = None
        if on is not None: bl.append((on, 10 ** 9))
        al += [T[t] for t in sorted(T)[2:] if not (t in ld or any(x - 1 <= t <= y + 1 for x, y in bl))]
    return sorted(al)
def line(name, files): a = seen(files); return '| %s | %s | %.1f ms | %.1f ms | %.1f ms | %d |' % (name, f'{len(a):,}', sum(a) / len(a), a[int(len(a) * .99)], a[-1], sum(x > 16.67 for x in a)), a
G = lambda *d: sorted(sum((glob.glob(F + p) for p in d), []))
rows = [line('Every window of every place, opened once', G('win/*.tsv')), line('%d tests of menus, phone, apps, places and minigames' % len(G('scripts/*.tsv', 'scripts5/*.tsv', 'scripts6/*.tsv')), G('scripts/*.tsv', 'scripts5/*.tsv', 'scripts6/*.tsv')), line('Random buttons, sticks and fingers everywhere', G('hands/*.tsv'))]
moments = '\n'.join(r[0] for r in rows); top = lambda *p: '%.1f' % seen(G(*p))[-1]
f1 = lambda v: '%.1f' % v
def table():
    t = ['| Place | Processor | with Sony\'s library | Graphics chip | at the highest price | Draws |', '|---|--:|--:|--:|--:|--:|']
    for n, l in NAME + ZOOM: r = R[n]; t.append('| %s | %.1f (%.1f) | %.1f (%.1f) | %.1f (%.1f) | %.1f (%.1f) | %d |' % (l, r['cpu'], r['cpumax'], r['full'], r['fullmax'], r['chip'], r['chipmax'], r['slow'], r['slowmax'], r['draws']))
    return '\n'.join(t)
def before(): return '\n'.join(['| Place | Before | Now |', '|---|--:|--:|'] + ['| %s | %.1f (%.1f) | %.1f (%.1f) |' % (l, *OLD[n], R[n]['cpu'], R[n]['cpumax']) for n, l in NAME if n in OLD])
h = J['ghist']; n = sum(h); c = 0; chip99 = 0
for b, q in enumerate(h):
    c += q
    if c >= .99 * n: chip99 = b + 1; break
sc = {round(x, 1): (m, r) for x, m, r in J['scale']}
scale = '\n'.join('| %s | %s |' % ('As calculated' if x == 1.0 else 'If both chips need %d %% longer for everything' % round((x - 1) * 100), f'{sc[x][0]:,}') for x in sorted(sc))
M = dict(runs=J['runs'], total=f"{J['pictures']:,}", visible=f"{J['visible']:,}", cpu=f1(J['cpu'][0]), cpu99=f1(J['cpu99']), cpumax=f1(J['cpu'][1]), overcpu=J['over_cpu'], lib=f1(J['lib'][0]), lib99=f1(J['lib99']), libmax=f1(J['lib'][1]), overlib=J['over_lib'], chip=f1(J['chip'][0]), chip99=f1(chip99), chipmax=f1(J['chip'][1]), overchip=J['over_chip'], table=table(), before=before(), scale=scale, zhome=f1(R['z_home']['cpumax']), moments=moments, wstreet=top('win/win_1.tsv'), wspring=top('win/win_7.tsv'), battle=E.get('battle') or top('win/win_6.tsv'), **{k: v for k, v in E.items() if k != 'battle'})
s = open(S + 'scripts67/final/speed_template.md', encoding='utf-8').read()
for k, v in M.items(): s = s.replace('{%s}' % k, str(v))
print('left over:', re.findall(r'\{[a-z0-9]+\}', s)); open(out, 'w', encoding='utf-8').write(s); print('worst place', max((r['fullmax'], n) for n, r in R.items()), max((r['slowmax'], n) for n, r in R.items()))
