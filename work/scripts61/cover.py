"""cover.py <textures.pack> <dump>: which parts of one picture hide what lies below them. Works on 480 x 270 points."""
import sys, numpy as np; sys.path.insert(0, '/tmp/claude-0/s/686048721286/scratchpad/scripts61')
import struct, lz4.block
def alpha(pack, slot):
    pid, file, w, h, x, y, cw, ch, vw, vh, kind, smooth, wrap, only, packed, size, at = struct.unpack_from("<qIHHHHHHHHBBBBIIQ", pack, 16 + 48 * slot)
    b = np.frombuffer(lz4.block.decompress(pack[at:at + packed], uncompressed_size=size), np.uint8)
    if kind == 0: return b[3::4].reshape(vh, vw), (w, h, x, y, cw, ch)
    if kind == 4: return b.reshape(vh, vw), (w, h, x, y, cw, ch)
    n = {5: 256, 6: 16}[kind]; pal = b[:n * 4].reshape(n, 4)[:, 3]; i = b[n * 4:]
    if kind == 6: i = np.stack([i >> 4, i & 15], 1).reshape(vh, -1)[:, :vw].ravel()
    return pal[i].reshape(vh, vw), (w, h, x, y, cw, ch)
pack = open(sys.argv[1], 'rb').read(); W, H = 480, 270; tex = {}; rows = []; H_ = {}
for l in open(sys.argv[2]):
    v = l.split()
    if v[0] == 'G': rows.append((v, None, None, None)); continue
    slot_max = struct.unpack_from('<I', pack, 8)[0]; n = int(v[12]); q = np.array(v[13:], np.float32).reshape(n, 3, 5); slot = int(v[4]); slot = slot if slot < slot_max else -3; op = float(v[5]); cov = np.zeros((H, W), bool); hist = np.zeros(256, int); sol = np.zeros((H, W), bool)
    if slot >= 0 and slot not in tex: tex[slot] = alpha(pack, slot)
    for t in q:
        p = t[:, :2] / 2; x0, y0 = np.maximum(np.floor(p.min(0)).astype(int), 0); x1, y1 = np.ceil(p.max(0)).astype(int); x1 = min(x1, W); y1 = min(y1, H)
        if x1 <= x0 or y1 <= y0: continue
        d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-6: continue
        yy, xx = np.mgrid[y0:y1, x0:x1] + .5; b = ((xx - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (yy - p[0, 1])) / d; c = ((p[1, 0] - p[0, 0]) * (yy - p[0, 1]) - (xx - p[0, 0]) * (p[1, 1] - p[0, 1])) / d; a = 1 - b - c; ins = (a >= -1e-5) & (b >= -1e-5) & (c >= -1e-5)
        if not ins.any(): continue
        if slot >= 0:
            A = tex[slot][0]; u = a * t[0, 2] + b * t[1, 2] + c * t[2, 2]; w = a * t[0, 3] + b * t[1, 3] + c * t[2, 3]; ix = np.clip((u * A.shape[1]).astype(int), 0, A.shape[1] - 1); iy = np.clip((w * A.shape[0]).astype(int), 0, A.shape[0] - 1); al = A[iy, ix]
        else: al = np.full(ins.shape, 0 if slot == -3 else 255)
        hist += np.bincount(al[ins], minlength=256); va = (a * t[0, 4] + b * t[1, 4] + c * t[2, 4]); cov[y0:y1, x0:x1] |= ins; sol[y0:y1, x0:x1] |= ins & (al == 255) & (va > 254)
    plain = op >= .998 and int(v[6]) < 0 and int(v[7]) == 1 and int(v[8]) == 10 and v[9] == '0' and v[10] == '0'; rows.append((v + [hist] if False else v, cov, sol, plain)); H_[v[1] + ' ' + v[2]] = hist
N = W * H; hid = np.zeros((H, W), bool); out = []; total = seen = 0
for v, cov, sol, plain in reversed(rows):
    if cov is None: out.append('%s copy' % v[1]); continue
    vis = cov & ~hid; total += cov.sum(); seen += vis.sum(); add = (sol & ~hid).sum() if plain else 0
    if plain: hid |= sol
    out.append('%s %s part %s slot %s triangles %s: covers %.3f, seen %.3f, solid %.3f, hidden after it %.4f%s' % (v[0], v[1], v[2], v[4], v[12], cov.sum() / N, vis.sum() / N, sol.sum() / N if plain else 0, hid.sum() / N, '  <- all hidden below' if hid.all() else ''))
least = float(sys.argv[3]) if len(sys.argv) > 3 else .08
print('%s: %.2f layers, %.2f seen' % (sys.argv[2].split('/')[-1], total / N, seen / N))
stop = False
for o in reversed(out):
    m = o.split('covers ')
    if len(m) < 2 or float(m[1].split(',')[0]) >= least: print('  ' + o)

big = [k for k in H_ if H_[k].sum() > .7 * N]
for k in big:
    h = H_[k]; print('  alpha of %s: 255 %.3f, 250-254 %.3f, 200-249 %.3f, 1-199 %.3f, 0 %.3f' % (k, h[255] / N, h[250:255].sum() / N, h[200:250].sum() / N, h[1:200].sum() / N, h[0] / N))
