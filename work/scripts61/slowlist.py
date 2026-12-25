# the slow pictures of runs on the timing model: python3 -I slowlist.py <limit ms> <folder or files...>
import glob, os, re, sys
lim = float(sys.argv[1]); files = []
for a in sys.argv[2:]: files += sorted(glob.glob(a + '/*.tsv')) if os.path.isdir(a) else [a]
n = over = hid = 0; al = []
for f in files:
    F = {}
    for l in open(f):
        if l[0] == 'F':
            a = l.split('\t'); F[int(a[1])] = int(a[2]) / 444e3
    bl = []; ld = set(); on = None
    try:
        for l in open(f[:-4] + '.log', errors='replace'):
            k = re.search(r'\[load\] (\d+)', l)
            if k: ld.add(int(k[1]) - 1) # in this picture a place was loaded: the loading heart was on the screen
            m = re.search(r'\[black\] (\d+) (\d)', l)
            if m:
                if m[2] == '1': on = int(m[1])
                elif on is not None: bl.append((on, int(m[1]))); on = None
    except OSError: pass
    if on is not None: bl.append((on, 10**9))
    ts = sorted(F); r = []
    for t in ts[2:]:
        b = t in ld or any(x - 1 <= t <= y + 1 for x, y in bl); n += not b; hid += b
        if not b: al.append(F[t])
        if F[t] > lim: r.append('%d:%.1f%s' % (t, F[t], 'b' if b else '')); over += (not b and F[t] > 16.67)
    if r: print(os.path.basename(f)[:-4], ' '.join(r)[:300])
al.sort()
print('files', len(files), 'seen', n, 'black', hid, 'over 16.67:', over, 'average %.2f, 99%% %.2f, 99.9%% %.2f, most %.2f' % (sum(al) / len(al), al[int(len(al) * .99)], al[int(len(al) * .999)], al[-1]))
