"""speedmd2.py <proof.json> <out.md>: writes SPEED.md; every number of the measurement comes from the result files"""
import sys, re, json
sys.path.insert(0, '/tmp/claude-0/s/686048721286/scratchpad/scripts61')
import evid
S = '/tmp/claude-0/s/686048721286/scratchpad/'; J = json.load(open(sys.argv[1])); out = sys.argv[2]; X = '.z'
OLD = dict(title=(7.4, 7.7), settings=(8.2, 8.8), home=(8.5, 12.1), walk=(8.4, 12.5), phone=(10.8, 14.8), night=(7.9, 11.0), street=(4.2, 6.3), balcony=(2.8, 3.7), switch=(2.5, 5.1), ride=(6.8, 31.0), battle=(1.7, 2.9), spring=(3.7, 6.0), story0=(7.8, 78.6), chat=(3.3, 9.2))
NAME = [('title', 'Title'), ('settings', 'Settings'), ('home', 'Home, by day'), ('walk', 'Walking at home'), ('night', 'Home, evening'), ('midnight', 'Home, midnight'), ('phone', 'Phone'), ('street', 'Night street'), ('balcony', 'Balcony'), ('switch', 'Going out'), ('ride', 'Delivery ride'), ('battle', 'Battle'), ('spring', 'Hot spring'), ('story0', 'First story'), ('chat', 'Chat')]
ZOOM = [('z_home', 'Zooming at home'), ('z_street', 'Zooming in the street'), ('z_balcony', 'Zooming on the balcony'), ('z_spring', 'Zooming at the hot spring')]
R = {n: evid.row(n, X) for n, _ in NAME}
for n, _ in ZOOM: R[n] = evid.row(n, X, n + X)
def table():
    t = ['| Place | Processor | with Sony\'s library | Graphics chip | at the highest price | Draws |', '|---|--:|--:|--:|--:|--:|']
    for n, l in NAME + ZOOM: r = R[n]; t.append('| %s | %.1f (%.1f) | %.1f (%.1f) | %.1f (%.1f) | %.1f (%.1f) | %d |' % (l, r['cpu'], r['cpumax'], r['full'], r['fullmax'], r['chip'], r['chipmax'], r['slow'], r['slowmax'], r['draws']))
    return '\n'.join(t)
def before(): return '\n'.join(['| Place | Before | Now |', '|---|--:|--:|'] + ['| %s | %.1f (%.1f) | %.1f (%.1f) |' % (l, *OLD[n], R[n]['cpu'], R[n]['cpumax']) for n, l in NAME if n in OLD])
f1 = lambda v: '%.1f' % v
h = J['ghist']; n = sum(h); c = 0; chip99 = 0
for b, q in enumerate(h):
    c += q
    if c >= .99 * n: chip99 = b + 1; break
sc = {round(x, 1): (m, r) for x, m, r in J['scale']}
scale = '\n'.join('| %s | %s |' % ('As calculated' if x == 1.0 else 'If both chips need %d %% longer for everything' % round((x - 1) * 100), f'{sc[x][0]:,}') for x in sorted(sc))
M = dict(runs=J['runs'], total=f"{J['pictures']:,}", visible=f"{J['visible']:,}", cpu=f1(J['cpu'][0]), cpu99=f1(J['cpu99']), cpumax=f1(J['cpu'][1]), overcpu=J['over_cpu'], lib=f1(J['lib'][0]), lib99=f1(J['lib99']), libmax=f1(J['lib'][1]), overlib=J['over_lib'], chip=f1(J['chip'][0]), chip99=f1(chip99), chipmax=f1(J['chip'][1]), overchip=J['over_chip'], table=table(), before=before(), scale=scale, zhome=f1(R['z_home']['cpumax']), agree=J.get('agree', '?'), headline=J.get('headline', '{headline}'), heavy=J.get('heavy', '{heavy}'))
s = open(S + 'scripts61/speed_template2.md', encoding='utf-8').read()
for k, v in M.items(): s = s.replace('{%s}' % k, str(v))
print('left over:', re.findall(r'\{[a-z0-9]+\}', s)); open(out, 'w', encoding='utf-8').write(s)
