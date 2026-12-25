"""queue3.py <pairs file or 'tsv px log'...>: plays every picture of a run against the console's display with its own costs: the processor's time from the timing model, plus this picture's calls of Sony's library (draws x 18.1 us, drawing targets x 0.159 ms), and
the graphics chip's time from the count of this very picture (each full-screen layer at least 0.79 ms). Two display buffers: the hand-over of a picture waits until the one before is on the screen; the chip starts when the program has finished the picture and the chip the one before.
Reports pictures that needed more than one refresh although nothing was black. SHIFT: tick of the count minus tick of the timing (the PC build counts one more)."""
import sys, os, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evid import cols, chip, DRAW, SCENE
T = 1000 / 60; SHIFT = int(os.environ.get('SHIFT', '1')); X = float(os.environ.get('SCALE', '1'))
def black_of(log):
    out = []; on = None # stretches behind the game's black; a picture in which a place was loaded (the loading heart is on the screen) as (tick, tick, 'load')
    if log and os.path.exists(log):
        text = open(log, errors='replace').read(); out += [(int(m[1]) - 1, int(m[1]) - 1, 'load') for m in re.finditer(r'\[load\] (\d+)', text)]
        for m in re.finditer(r'\[black\] (\d+) (\d)', text):
            if m[2] == '1': on = int(m[1])
            elif on is not None: out.append((on, int(m[1]))); on = None
        if on is not None: out.append((on, 10 ** 9))
    return out
def hidden(t, black): return any(t == b[0] if len(b) == 3 else b[0] - 1 <= t <= b[1] + 1 for b in black)
def run(tsv, px, log=None):
    P = {}
    for l in open(px):
        v = cols(l)
        if v: P[v[0]] = v
    black = black_of(log); rows = []; lost = 0
    for l in open(tsv):
        if l[0] != 'F': continue
        a = l.split('\t'); t = int(a[1]); ms = int(a[2]) / 444e3 * X; p = P.get(t + SHIFT)
        if p is None: lost += 1; continue
        rows.append((t, ms, DRAW * p[22] + SCENE * p[23], chip(p[1:20])[1], hidden(t, black), p[22]))
    return rows, lost
def play(rows):
    c = 0.0; V = [-3 * T, -2 * T, -T]; done = -T; late = []
    for k, (tick, ms, lib, G, hid, n) in enumerate(rows):
        e = c + ms + lib; g = max(e, done, V[-1]) + G; done = g; v = max((math.floor(g / T + 1e-9) + 1) * T, V[-1] + T); miss = round((v - V[-1]) / T) - 1
        if miss > 0 and not hid and k > 4: late.append((miss, tick, ms, lib, G))
        c = max(e, V[-1]); V.append(v); del V[:-4]
    return late
if __name__ == '__main__':
    jobs = [l.split() for l in open(sys.argv[1])] if len(sys.argv) == 2 else [sys.argv[1:]]; N = H = L = M = 0; all_late = []; most = []; over = 0; s1 = s2 = s3 = 0.0; hist = {}
    for j in jobs:
        rows, lost = run(*j); n = os.path.basename(j[0])[:-4]; N += len(rows); M += lost; vis = [r for r in rows if not r[4]]; H += len(rows) - len(vis)
        for r in vis: s1 += r[1]; s2 += r[1] + r[2]; s3 += r[3]; over += r[1] + r[2] > T; most.append((r[1] + r[2], n, r)); b = min(20, int(r[1] + r[2])); hist[b] = hist.get(b, 0) + 1
        for q in play(rows): L += q[0]; all_late.append((q, n))
        most.sort(key=lambda m: -m[0]); del most[60:]
    V = N - H; print('%d pictures of %d runs (%d without a count), %d black or a change of scene' % (N, len(jobs), M, H)); print('visible: processor %.2f ms on average, with the library %.2f, graphics chip %.2f; processor with library over 16.67: %d' % (s1 / V, s2 / V, s3 / V, over))
    k = 0; line = []
    for b in range(21): k += hist.get(b, 0); line.append('%d: %.3f' % (b + 1, 100 * k / V))
    print('per cent of the visible pictures below ... ms: ' + ', '.join(line[3:20:2])); print('refreshes without a new picture: %d of %d (%.4f %%)' % (L, V, 100 * L / V))
    for q, n in sorted(all_late, key=lambda a: -a[0][2])[:12]: print('   late by %d: %s %d (processor %.1f + library %.1f, chip %.1f)' % (q[0], n, q[1], q[2], q[3], q[4]))
    print('slowest: ' + ', '.join('%s %d: %.1f + %.1f, chip %.1f' % (n, r[0], r[1], r[2], r[3]) for _, n, r in most[:int(os.environ.get('SHOW', '6'))]))
