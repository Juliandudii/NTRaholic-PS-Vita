"""proof.py <folder with .tsv/.draws/.log> <out.json> [folders with .px ...]: puts the final measurement together, picture by picture.
.tsv: the processor's time of each picture on the model; .draws: how many drawings and targets that very picture had on the simulated console; .px: the graphics chip's work of the same picture, counted by the PC build.
First it finds how the picture numbers of the records belong together (the shift with the most equal numbers of drawings) and says how many agree; then the costs and the display."""
import sys, os, re, json, glob, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evid import cols, chip, DRAW, SCENE
from queue3 import black_of, hidden, play, T
WORST = os.environ.get('WORST') == '1'   # the graphics chip's time: always the heaviest of the picture and its two neighbours
def counts(f, only=False):
    d = {}
    for l in open(f):
        v = cols(l)
        if v: d[v[0]] = (v[22], v[23]) if only else (v[22], v[23], chip(v[1:20]))
    return d
def times(f):
    d = {}
    for l in open(f):
        if l[0] == 'F': a = l.split('\t'); d[int(a[1])] = int(a[2]) / 444e3
    return d
def best(a, b, span=range(-4, 5)):
    r = []
    for s in span:
        k = [t for t in a if t + s in b]; e = sum(a[t][:2] == b[t + s][:2] for t in k)
        if k: r.append((e / len(k), -abs(s), s, len(k), e))
    return max(r) if r else (0, 0, 0, 0, 0)
def local(D, P, ticks, span=8, half=20):   # the offset may change during a run (a page that opens a picture earlier): for each picture the one with the most equal neighbours
    if not D: return {t: 1 for t in ticks}
    sh = list(range(-span, span + 1)); lo, hi = min(ticks), max(ticks); n = hi - lo + 1; sums = []
    for q in sh:
        a = [0] * (n + 1)
        for i in range(n): t = lo + i; a[i + 1] = a[i] + (t in D and t + q in P and D[t][:2] == P[t + q][:2])
        sums.append(a)
    out = {}; last = 1
    for t in ticks:
        i = t - lo; x, y = max(0, i - half), min(n, i + half + 1); v = [a[y] - a[x] for a in sums]; m = max(v); c = [q for q, w in zip(sh, v) if w == m]; last = min(c, key=lambda q: (abs(q - last), abs(q - 1))); out[t] = last
    return out
def main(folder, out, pxs):
    names = sorted(os.path.basename(f)[:-4] for f in glob.glob(folder + '/*.tsv')); R = {}; rows_all = {}; none = []; worst = []
    for n in names:
        F = times('%s/%s.tsv' % (folder, n)); D = counts('%s/%s.draws' % (folder, n), True) if os.path.exists('%s/%s.draws' % (folder, n)) else {}
        px = next((p for p in ('%s/%s.px' % (d, n) for d in pxs) if os.path.exists(p)), None); P = counts(px) if px else {}
        if not F or not P: none.append(n); continue
        ticks = sorted(F); off = local(D, P, ticks); known = [t for t in ticks if t in D and t + off[t] in P]; k = len(known); eq = sum(D[t][:2] == P[t + off[t]][:2] for t in known); e = eq / max(1, k); sh = off[ticks[0]]; black = black_of('%s/%s.log' % (folder, n)); rows = []; lost = 0
        for t in ticks:
            q = P.get(t + off[t]); near = [P[u][2][1] for u in (t + off[t] - 1, t + off[t], t + off[t] + 1) if u in P]; d = D.get(t) or (q and q[:2])
            if q is None: lost += 1; continue
            rows.append((t, F[t], DRAW * d[0] + SCENE * d[1], max(near) if WORST else q[2][1], hidden(t, black), d[0]))
        rows_all[n] = rows; R[n] = dict(pictures=len(rows), lost=lost, shift=sh, compared=k, equal=eq); worst.append((e, n, k, k - eq, sh))
    worst.sort(); print('%d runs, %d without a count %s' % (len(R), len(none), none[:4])); c = sum(r['compared'] for r in R.values()); print('drawings and targets equal in %d of %d pictures of both records (%.3f %%); least: %s' % (sum(r['equal'] for r in R.values()), c, 100 * sum(r['equal'] for r in R.values()) / max(1, c), ', '.join('%s %.1f %% (%d differ, shift %d)' % (n, 100 * e, d, s) for e, n, k, d, s in worst[:4]))); print('shifts:', {s: sum(r['shift'] == s for r in R.values()) for s in sorted({r['shift'] for r in R.values()})})
    V = [(r, n) for n, rs in rows_all.items() for r in rs if not r[4]]; N = sum(len(r) for r in rows_all.values()); late = [(q, n) for n, rs in rows_all.items() for q in play(rs)]
    cpu = sorted(r[1] for r, n in V); lib = sorted(r[1] + r[2] for r, n in V); g = sorted(r[3] for r, n in V); pc = lambda a, p: a[min(len(a) - 1, int(len(a) * p))]
    res = dict(runs=len(R), pictures=N, visible=len(V), cpu=(sum(cpu) / len(cpu), cpu[-1]), lib=(sum(lib) / len(lib), lib[-1]), chip=(sum(g) / len(g), g[-1]), cpu99=pc(cpu, .99), cpu999=pc(cpu, .999), lib99=pc(lib, .99), lib999=pc(lib, .999), over_cpu=sum(x > T for x in cpu), over_lib=sum(x > T for x in lib), over_chip=sum(x > T for x in g), missed=sum(q[0] for q, n in late), hist=[sum(b <= x < b + 1 for x in lib) for b in range(0, 40)], ghist=[sum(b <= x < b + 1 for x in g) for b in range(0, 40)])
    print('%d pictures, %d visible' % (N, len(V))); print('processor %.2f average, %.2f at 99 %%, %.2f at 99.9 %%, %.2f at most, %d over a refresh' % (res['cpu'][0], res['cpu99'], res['cpu999'], res['cpu'][1], res['over_cpu'])); print('with the library %.2f average, %.2f at 99 %%, %.2f at 99.9 %%, %.2f at most, %d over a refresh' % (res['lib'][0], res['lib99'], res['lib999'], res['lib'][1], res['over_lib'])); print('graphics chip %.2f average, %.2f at most, %d over' % (*res['chip'], res['over_chip']))
    print('refreshes without a new picture: %d of %d' % (res['missed'], len(V)))
    for q, n in sorted(late, key=lambda a: -a[0][2])[:20]: print('   late by %d: %s %d (processor %.1f + library %.1f, chip %.1f)' % (q[0], n, q[1], q[2], q[3], q[4]))
    top = sorted(V, key=lambda a: -(a[0][1] + a[0][2])); seen = {}
    for r, n in top[:3000]:
        if len(seen) >= int(os.environ.get('SHOW', '14')): break
        if n not in seen: seen[n] = r[0]; print('   %-42s %5d  processor %.1f + library %.1f, chip %.1f' % (n, r[0], r[1], r[2], r[3]))
    # how much slower may the console be before a refresh is missed? every cost of both chips is multiplied
    res['scale'] = []
    for x in (1.0, 1.1, 1.2, 1.3, 1.4, 1.5):
        m = [(q, n) for n, rs in rows_all.items() for q in play([(t, a * x, b * x, c * x, h, k) for t, a, b, c, h, k in rs])]; res['scale'].append((x, sum(q[0] for q, n in m), len({n for q, n in m}))); print('   both chips %.1f times slower: %d refreshes missed in %d runs' % res['scale'][-1])
    res['late'] = [(q, n) for q, n in late]; res['top'] = [(n, r[0], r[1], r[2], r[3]) for r, n in top[:200]]; json.dump(res, open(out, 'w'))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3:])
