# winlist.py <limit ms> <out dir of windows.sh> [show]: the windows that took longest in the picture in which they appeared; names only with "show"
import glob, os, re, sys, zlib
lim = float(sys.argv[1]); show = len(sys.argv) > 3
for f in sorted(glob.glob(sys.argv[2] + '/win_*.tsv')):
    F = {}
    for l in open(f):
        if l[0] == 'F': a = l.split('\t'); F[int(a[1])] = int(a[2]) / 444e3
    log = open(f[:-4] + '.log', errors='replace').read(); W = [(int(m[1]), int(m[2]), int(m[3]), int(m[4]), m[5]) for m in re.finditer(r'\[window\] (\d+) number (\d+) graphics (\d+) texts (\d+) (.*)', log)]
    rows = []; used = set()
    for t, n, g, x, p in W:
        k = max((t, t + 1), key=lambda q: F.get(q, 0)); rows.append((F.get(k, 0), F.get(t + 1, 0), n, g, x, t, p)); used |= {t, t + 1}
    rest = sorted(((v, t) for t, v in F.items() if t not in used and v > lim), reverse=True)[:12]
    rows.sort(reverse=True); al = sorted(r[0] for r in rows)
    print('%s: %d windows, half of them under %.1f ms, over %.0f ms: %d, over 16.7: %d; other pictures: %s' % (os.path.basename(f)[:-4], len(rows), al[len(al) // 2] if al else 0, lim, sum(a > lim for a in al), sum(a > 16.67 for a in al), ' '.join('%d:%.1f' % (t, v) for v, t in rest)))
    for r in rows:
        if r[0] > lim: print('   %.1f ms (next %.1f): number %d at %d, %d graphics, %d texts%s' % (r[0], r[1], r[2], r[5], r[3], r[4], ' ' + r[6] if show else ''))
