"""pixcmp.py: the PC's count of the graphics chip's work beside the one of the simulated console, for the same places: own count and the count with the console's price of a layer, average and heaviest"""
import sys; sys.path.insert(0, '/tmp/claude-0/s/686048721286/scratchpad/scripts61')
from evid import chip, cols, S
def rows(f, a, b):
    o = []
    for l in open(f):
        v = cols(l)
        if v and a <= v[0] < b: o.append(v)
    return o
for l in open(S + 'v2/62/places.lst'):
    n, a, b = l.split('|')[:3]; a, b = int(a), int(b); p = rows(S + 'v2/62/pcpix/%s.px' % n, a, b)
    q = [cols(l) for l in open(S + 'v2/60/px/%s.txt' % n)]; q = [v for v in q if v][-(b - a):]
    f = lambda r: (sum(chip(v[1:20])[0] for v in r) / len(r), max(chip(v[1:20])[0] for v in r), sum(chip(v[1:20])[1] for v in r) / len(r), max(chip(v[1:20])[1] for v in r), max(v[22] for v in r), max(v[23] for v in r))
    x, y = f(p), f(q); print('%-10s PC %5.2f/%5.2f %5.2f/%5.2f draws %3d targets %2d | console %5.2f/%5.2f %5.2f/%5.2f draws %3d targets %2d | difference %+5.2f %+5.2f' % ((n,) + x + y + (x[1] - y[1], x[3] - y[3])))
