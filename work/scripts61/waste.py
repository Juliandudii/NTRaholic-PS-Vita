"""waste.py <textures.pack> <dump>...: per picture: layers of figures and sprites, how much of them is empty (nothing of the picture there), and what remains if empty cells are left out"""
import sys, struct, numpy as np, lz4.block
pack = open(sys.argv[1], 'rb').read(); N0 = struct.unpack_from('<I', pack, 8)[0]; tex = {}; G = 1
def alpha(slot):
    if slot in tex: return tex[slot]
    pid, file, w, h, x, y, cw, ch, vw, vh, kind, smooth, wrap, only, packed, size, at = struct.unpack_from("<qIHHHHHHHHBBBBIIQ", pack, 16 + 48 * slot); b = np.frombuffer(lz4.block.decompress(pack[at:at + packed], uncompressed_size=size), np.uint8)
    if kind == 0: a = b[3::4].reshape(vh, vw)
    elif kind == 4: a = b.reshape(vh, vw)
    else:
        n = {5: 256, 6: 16}[kind]; pal = b[:n * 4].reshape(n, 4)[:, 3]; i = b[n * 4:]
        if kind == 6: i = np.stack([i >> 4, i & 15], 1).reshape(vh, -1)[:, :vw].ravel()
        a = pal[i].reshape(vh, vw)
    tex[slot] = a; return a
W, H = 480, 270
for f in sys.argv[2:]:
    tot = {'L': 0, 'M': 0, 'S': 0}; emp = {'L': 0, 'M': 0, 'S': 0}; quad = 0; rows = []
    for l in open(f):
        v = l.split()
        if v[0] == 'G': continue
        n = int(v[12]); q = np.array(v[13:], np.float32).reshape(n, 3, 5); slot = int(v[4]); k = 'S' if v[0] == 'S' else 'M' if int(v[6]) >= 0 else 'L'
        if slot < 0 or slot >= N0: continue
        A = alpha(slot); c0 = e0 = 0
        for t in q:
            p = t[:, :2] / 2; x0, y0 = np.maximum(np.floor(p.min(0)).astype(int), 0); x1, y1 = np.ceil(p.max(0)).astype(int); x1 = min(x1, W); y1 = min(y1, H)
            if x1 <= x0 or y1 <= y0: continue
            d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
            if abs(d) < 1e-6: continue
            yy, xx = np.mgrid[y0:y1, x0:x1] + .5; b = ((xx - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (yy - p[0, 1])) / d; c = ((p[1, 0] - p[0, 0]) * (yy - p[0, 1]) - (xx - p[0, 0]) * (p[1, 1] - p[0, 1])) / d; a = 1 - b - c; ins = (a >= -1e-5) & (b >= -1e-5) & (c >= -1e-5); m = ins.sum()
            if not m: continue
            u = a * t[0, 2] + b * t[1, 2] + c * t[2, 2]; w = a * t[0, 3] + b * t[1, 3] + c * t[2, 3]; al = A[np.clip((w * A.shape[0]).astype(int), 0, A.shape[0] - 1), np.clip((u * A.shape[1]).astype(int), 0, A.shape[1] - 1)][ins]
            c0 += m; e0 += (al == 0).sum()
        tot[k] += c0; emp[k] += e0; rows.append((e0, v[0], v[1], v[2], n, c0))
        if n == 2: quad += e0
    r = lambda x: x / (W * H); rows.sort(reverse=True)
    print('%-28s sprites %.2f (empty %.2f), figure %.2f (empty %.2f), masked %.2f (empty %.2f); empty in parts of 2 triangles %.2f; most: %s' % (f.split('/')[-1][:-4], r(tot['S']), r(emp['S']), r(tot['L']), r(emp['L']), r(tot['M']), r(emp['M']), r(quad), ', '.join('%s%s/%s %d tri %.2f of %.2f' % (x[1], x[2], x[3], x[4], r(x[0]), r(x[5])) for x in rows[:7])))
