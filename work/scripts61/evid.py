"""evid.py: every place of the final measurement in one table: processor (model, then with the cost of Sony's graphics library as measured on a real console), graphics chip (own count, then with the console's cost of a full-screen layer)"""
import sys, os, re
S = '/tmp/claude-0/s/686048721286/scratchpad/'
KIND = ['tex', 'clip', 'alpha', 'straight', 'pma', 'copy', 'overlay', 'soft', 'hue', 'sdf', 'vig', 'grade', 'l2d', 'l2dm', 'mask', 'l2dc', 'maskin', 'clear', 'stencil']
TEX = [1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 0, 1, 1, 2, 1, 1, 1, 0, 0]; INS = [6, 7, 5, 7, 6, 3, 20, 34, 18, 16, 24, 18, 6, 9, 8, 3, 5, 2, 1]
FULL = 960 * 544; DRAW, SCENE, LAYER = .0181, .159, .79      # ms: a draw, a drawing target, a full-screen layer (Radical, docs/vita-engine.md; the highest value of each)
def cols(line):   # tick, 19 kinds of pixels, bytes, corners, draws, targets; files from before the seventeenth program have one kind less
    v = [int(x) for x in line.split()]
    if len(v) == 23: v.insert(17, 0)
    return v if len(v) == 24 else None
def chip(p):
    reads = sum(a * b for a, b in zip(p, TEX)) / 1776e3; ins = sum(a * b for a, b in zip(p, INS)) / 3552e3
    slow = sum(max(LAYER * n / FULL, n * i / 3552e3) if k not in ('stencil',) else n * i / 3552e3 for k, n, i in zip(KIND, p, INS))
    return max(reads, ins), slow
def load(name, suffix='.f', px=None):
    F = {}
    for l in open(S + 'a9/r/%s%s.tsv' % (name, suffix)):
        if l[0] == 'F': c = l.split('\t'); F[int(c[1])] = int(c[2]) / 444e3
    P = {}
    f = S + 'v2/60/px/%s.txt' % (px or name)
    if os.path.exists(f):
        for l in open(f):
            v = cols(l)
            if v: P[v[0]] = v
    return F, P
def row(name, suffix='.f', px=None):
    F, P = load(name, suffix, px); t = sorted(F); a = [F[k] for k in t]; both = [k for k in t if k in P]
    use = [P[k] for k in both] or list(P.values())[-len(t):]
    lib = [DRAW * v[22] + SCENE * v[23] for v in use]; full = [F[k] + DRAW * P[k][22] + SCENE * P[k][23] for k in both] if both else [x + max(lib) for x in a]
    g = [chip(v[1:20]) for v in use]
    return dict(name=name, n=len(a), cpu=sum(a) / len(a), cpumax=max(a), full=sum(full) / len(full), fullmax=max(full), chip=sum(x[0] for x in g) / len(g), chipmax=max(x[0] for x in g), slow=sum(x[1] for x in g) / len(g), slowmax=max(x[1] for x in g), draws=max(v[22] for v in use), targets=max(v[23] for v in use), joined=len(both))
if __name__ == '__main__':
    print('%-10s %5s | %6s %6s | %6s %6s | %6s %6s | %6s %6s | %5s %4s %s' % ('', 'n', 'cpu', 'max', '+lib', 'max', 'chip', 'max', 'floor', 'max', 'draws', 'targ', 'joined'))
    for n in sys.argv[1:]:
        try: r = row(n)
        except Exception as e: print(n, repr(e)[:80]); continue
        print('%-10s %5d | %6.2f %6.2f | %6.2f %6.2f | %6.1f %6.1f | %6.1f %6.1f | %5d %4d %d' % (r['name'], r['n'], r['cpu'], r['cpumax'], r['full'], r['fullmax'], r['chip'], r['chipmax'], r['slow'], r['slowmax'], r['draws'], r['targets'], r['joined']))
