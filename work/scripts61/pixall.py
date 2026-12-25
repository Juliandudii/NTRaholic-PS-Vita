"""pixall.py <folder with *.px + *.log> [filter]: the graphics chip in whole stories: average and heaviest visible picture of every run, by the own count and with the console's price of a layer"""
import sys, glob, os, re; sys.path.insert(0, '/tmp/claude-0/s/686048721286/scratchpad/scripts61')
from evid import chip, cols, S, KIND, FULL
d = sys.argv[1]; pick = sys.argv[2] if len(sys.argv) > 2 else r'^(story|replay|chat)_'; out = []; total = 0; h = [0] * 12; over = []
for f in sorted(glob.glob(d + '/*.px')):
    n = os.path.basename(f)[:-3]
    if not re.search(pick, n): continue
    log = open(d + '/' + n + '.log', errors='replace').read(); black = []; on = None
    for m in re.finditer(r'\[black\] (\d+) (\d)', log):
        if m[2] == '1': on = int(m[1])
        elif on is not None: black.append((on, int(m[1]))); on = None
    if on is not None: black.append((on, 10**9))
    best = (0,); own = 0; a = b = k = 0; run = 0; longest = 0
    for l in open(f):
        v = cols(l)
        if not v or any(x <= v[0] <= y for x, y in black): continue
        c, s = chip(v[1:20]); a += c; b += s; k += 1; own = max(own, c); h[min(11, int(s // 1.5))] += 1
        if s > best[0]: best = (s, c, v)
        if s > 1000 / 60: run += 1; longest = max(longest, run); over.append((s, n, v[0]))
        else: run = 0
    total += k
    if k: out.append((best[0], n, best[1], own, a / k, b / k, k, longest, best[2]))
out.sort(key=lambda o: -o[0])
print('%d runs, %d visible pictures; average %.2f ms by the own count, %.2f ms with the price; over 16.67: %d' % (len(out), total, sum(o[4] * o[6] for o in out) / total, sum(o[5] * o[6] for o in out) / total, len(over)))
print('by time: ' + ', '.join('%.1f-%.1f ms %.2f %%' % (i * 1.5, i * 1.5 + 1.5, 100 * x / total) for i, x in enumerate(h) if x))
for o in out[:int(os.environ.get('N', '14'))]: print('%-46s heaviest %5.2f (own %5.2f) at %d, average %5.2f, longest over the limit %d: %s; %d draws, %d targets' % (o[1], o[0], o[2], o[8][0], o[5], o[7], ' '.join('%s %.1f' % (x, y / FULL) for x, y in zip(KIND, o[8][1:20]) if y > FULL * .05), o[8][22], o[8][23]))
