f='/tmp/claude-0/s/686048721286/scratchpad/scripts61/proof.py'; s=open(f,encoding='utf-8').read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
one("def main(folder, out, pxs):","""def local(D, P, ticks, span=8, half=20):   # the offset may change during a run (a page that opens a picture earlier): for each picture the one with the most equal neighbours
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
def main(folder, out, pxs):""")
one("e, _, sh, k, eq = best(D, P) if D else (0, 0, 1, 0, 0);","ticks = sorted(F); off = local(D, P, ticks); known = [t for t in ticks if t in D and t + off[t] in P]; k = len(known); eq = sum(D[t][:2] == P[t + off[t]][:2] for t in known); e = eq / max(1, k); sh = off[ticks[0]];")
one("for t in sorted(F):\n            q = P.get(t + sh);","for t in ticks:\n            q = P.get(t + off[t]); near = [P[u][2][1] for u in (t + off[t] - 1, t + off[t], t + off[t] + 1) if u in P];")
one("rows.append((t, F[t], DRAW * d[0] + SCENE * d[1], q[2][1], any(x - 1 <= t <= y + 1 for x, y in black) or F[t] > 200, d[0]))","rows.append((t, F[t], DRAW * d[0] + SCENE * d[1], max(near) if WORST else q[2][1], any(x - 1 <= t <= y + 1 for x, y in black) or F[t] > 200, d[0]))")
one("def counts(f, only=False):","WORST = os.environ.get('WORST') == '1'   # the graphics chip's time: always the heaviest of the picture and its two neighbours\ndef counts(f, only=False):")
open(f,'w',encoding='utf-8').write(s)
