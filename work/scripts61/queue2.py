"""queue2.py <folder with tsv + log> [chip ms] [filter]: plays the measured times of every picture against the console's display, with the cost of Sony's graphics library added to each picture: the most draws of the whole run x 18.1 us + the most drawing targets x 159 us (the highest values measured on a console). Counts refreshes of the screen without a new picture outside of black screens and scene changes.
Two display buffers, as in vitaGL here: the hand-over of a picture waits until the one before is on the screen; the chip starts when the program has finished the picture and the chip the one before."""
import sys, glob, re, os, math
S = '/tmp/claude-0/s/686048721286/scratchpad/'; d = sys.argv[1]; Gs = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '10,12.7,14.7').split(',')]; pick = sys.argv[3] if len(sys.argv) > 3 else ''; T = 1000 / 60
def most(n):
    """the most draws and targets of the same run on the PC"""
    k = re.sub(r'_[0-9]$', '', n); f = None
    m = re.match(r'(story|replay)_(.*)$', k); sc = n[-1]
    if m:
        for g in glob.glob(S + 'own_n/%s%s/%s.log' % (sc, m[1], m[2])): f = g
    elif n.startswith('chat_'): f = S + 'own_n/chat/%s.log' % n[5:]
    if f and os.path.exists(f):
        x = re.search(r'most in one frame: (\d+) draws', open(f, errors='replace').read())
        if x: return int(x[1])
    return None
runs = []; unknown = 0
for t in sorted(glob.glob(d + '/*.tsv')):
    n = os.path.basename(t)[:-4]
    if pick and not re.search(pick, n): continue
    log = open(d + '/' + n + '.log', errors='replace').read() if os.path.exists(d + '/' + n + '.log') else ''; black = []; on = None
    for m in re.finditer(r'\[black\] (\d+) (\d)', log):
        if m[2] == '1': on = int(m[1])
        elif on is not None: black.append((on, int(m[1]))); on = None
    if on is not None: black.append((on, 10**9))
    k = most(n)
    if k is None: unknown += 1; k = 312
    lib = k * .0181 + 4 * .159; rows = []
    for l in open(t):
        if l.startswith('F\t'):
            a = l.split('\t'); tick = int(a[1]); ms = int(a[2]) / 444000; rows.append((tick, ms, ms + lib, any(x - 1 <= tick <= y + 1 for x, y in black) or ms > 200))
    runs.append((n, rows, lib))
total = sum(len(r) for _, r, _ in runs); hid = sum(q[3] for _, r, _ in runs for q in r); vis = [(q[1], q[2], n, q[0]) for n, r, _ in runs for q in r if not q[3]]
print('%d pictures in %d runs (%d without a PC log), %d of them black or a change of scene' % (total, len(runs), unknown, hid))
if vis:
    vis.sort(reverse=True); print('visible: average %.2f ms, slowest %s' % (sum(v[0] for v in vis) / len(vis), ', '.join('%.1f (%s %d)' % (v[0], v[2], v[3]) for v in vis[:5]))); w = sorted(vis, key=lambda v: -v[1])
    print('with the library: average %.2f ms, slowest %s; over 16.67: %d' % (sum(v[1] for v in vis) / len(vis), ', '.join('%.1f (%s %d)' % (v[1], v[2], v[3]) for v in w[:5]), sum(v[1] > T for v in vis)))
    h = [0] * 9
    for v in vis: h[min(8, int(v[1] // 2))] += 1
    print('visible pictures by time with the library: ' + ', '.join('%d-%d ms %.2f %%' % (i * 2, i * 2 + 2, 100 * x / len(vis)) for i, x in enumerate(h)))
for G in Gs:
    late = 0; where = []
    for n, rows, _ in runs:
        c = 0.0; V = [-3 * T, -2 * T, -T]; done = -T
        for tick, ms, full, h in rows:
            e = c + full; free = V[-1]; g = max(e, done, free) + (0.5 if h else G); done = g
            v = max((math.floor(g / T + 1e-9) + 1) * T, V[-1] + T); miss = round((v - V[-1]) / T) - 1 if tick > rows[0][0] + 4 else 0
            if miss > 0 and not h: late += miss; where.append((miss, n, tick, full))
            c = max(e, V[-1]); V.append(v)
            if len(V) > 8: del V[0]
    print('graphics chip %.1f ms for every picture: %d refreshes without a new picture (%.4f %%)%s' % (G, late, 100 * late / max(1, total), ': ' + ', '.join('%s %d (%.1f ms)' % (n, t, m) for _, n, t, m in sorted(where, key=lambda w: -w[3])[:8]) if where else ''))
