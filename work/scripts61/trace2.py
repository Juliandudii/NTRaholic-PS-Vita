# prototype: redraws flat drawn pictures from their outlines, any size
import numpy as np, time

def ranks(px, most=64):
    """The colours of the picture from transparent over light to dark, and the rank of every pixel."""
    v = px.reshape(-1, 4).astype(np.uint32); key = v[:, 0] | v[:, 1] << 8 | v[:, 2] << 16 | v[:, 3] << 24
    u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True); c = np.stack([u & 255, u >> 8 & 255, u >> 16 & 255, u >> 24], 1).astype(np.float32)
    a = c[:, 3] / 255; lum = (c[:, :3] @ np.array([.299, .587, .114], np.float32)) + 255 * (1 - a) # over white
    order = np.lexsort((-lum, a > 0)); rk = np.empty(len(u), np.int32); rk[order] = np.arange(len(u)); return c[order], rk[inv].reshape(px.shape[:2])

def contours(rk, levels):
    """All borders between pixels, once for every level that separates them: middle, normal (from dark to light), next, previous, and the number of the pair of pixels."""
    h, w = rk.shape; q = np.zeros((h + 2, w + 2), np.int32); q[1:-1, 1:-1] = rk; H, W = q.shape
    n5 = 7; box = lambda m: _box(m, n5)
    M, N, NX, PAIR = [], [], [], []; base = 0
    for k in levels:
        m = q >= k; d = m.astype(np.float32); thin = box(d) < .5                 # where the dark part is the smaller one it stays connected
        # id of vertical cracks (y, x): between (y, x - 1) and (y, x), x = 1..W-1; horizontal (y, x): between (y - 1, x) and (y, x)
        v = m[:, 1:] != m[:, :-1]; g = m[1:] != m[:-1]; idv = np.full((H, W + 1), -1, np.int32); idh = np.full((H + 1, W), -1, np.int32)
        vy, vx = np.nonzero(v); vx = vx + 1; gy, gx = np.nonzero(g); gy = gy + 1; nv, nh = len(vy), len(gy)
        idv[vy, vx] = np.arange(nv); idh[gy, gx] = nv + np.arange(nh)
        up = m[vy, vx - 1]                                                         # dark on the west side: northwards
        east = m[gy - 1, gx]                                                       # dark above: eastwards
        nx = np.empty(nv + nh, np.int32)
        def conn(cy, cx):                                                        # corner (cy, cx) lies between the pixels (cy-1, cx-1) and (cy, cx): is dark joined there?
            return thin[np.clip(cy, 0, H - 1), np.clip(cx, 0, W - 1)]
        def step(sel, ey, ex, fl, fr, left, straight, right):
            L_, R_ = m[fl], m[fr]; c = conn(ey, ex); turn = np.where(L_ & ~R_, 0, np.where(~L_ & ~R_, 1, np.where(L_ & R_, 2, np.where(c, 2, 1)))) # 0 straight, 1 left, 2 right
            nx[sel] = np.where(turn == 0, straight, np.where(turn == 1, left, right))
        # north: from (y+1, x) to (y, x): ahead left (y-1, x-1), right (y-1, x)
        s = np.nonzero(up)[0]; y, x = vy[s], vx[s]; step(s, y, x, (y - 1, x - 1), (y - 1, x), idh[y, x - 1], idv[y - 1, x], idh[y, x])
        s = np.nonzero(~up)[0]; y, x = vy[s], vx[s]; step(s, y + 1, x, (y + 1, x), (y + 1, x - 1), idh[y + 1, x], idv[np.minimum(y + 1, H - 1), x], idh[y + 1, x - 1])
        s = np.nonzero(east)[0]; y, x = gy[s], gx[s]; step(nv + s, y, x + 1, (y - 1, x + 1), (y, x + 1), idv[y - 1, x + 1], idh[y, np.minimum(x + 1, W - 1)], idv[y, x + 1])
        s = np.nonzero(~east)[0]; y, x = gy[s], gx[s]; step(nv + s, y, x, (y, x - 1), (y - 1, x - 1), idv[y, x], idh[y, x - 1], idv[y - 1, x])
        mid = np.concatenate([np.stack([vx, vy + .5], 1), np.stack([gx + .5, gy], 1)]).astype(np.float32) - 1
        nor = np.concatenate([np.stack([np.where(up, 1, -1), np.zeros(nv)], 1), np.stack([np.zeros(nh), np.where(east, 1, -1)], 1)]).astype(np.float32)
        M.append(mid); N.append(nor); NX.append(nx + base); PAIR.append(np.concatenate([vy * W + vx, H * W + gy * W + gx])); base += nv + nh
    return tuple(np.concatenate(a) for a in (M, N, NX, PAIR))

def _box(m, n):
    p = np.pad(m, n // 2 + 0, "edge"); c = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0))); k = n
    s = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (n * n)
    return s[:m.shape[0], :m.shape[1]]

def smooth(mid, nor, nx, pair, rounds=160, limit=.45, hold=.004, order=2):
    """The smoothest outlines that still separate the middles of all pixels: every piece may move across itself by less than half a pixel."""
    n = len(mid); pv = np.empty(n, np.int32); pv[nx] = np.arange(n, dtype=np.int32); nn, pp = nx[nx], pv[pv]; u, first, inv = np.unique(pair, return_index=True, return_inverse=True); cnt = np.bincount(inv).astype(np.float32); m = len(u)
    U = nor[first]; t = np.zeros(m, np.float32); y = t.copy(); a = 1.; step = 1 / (16 + hold)
    for i in range(rounds):
        P = mid + nor * y[inv][:, None]; g = ((6 * P - 4 * (P[nx] + P[pv]) + P[nn] + P[pp]) * nor).sum(1)
        g = (np.bincount(inv, g, m) / cnt).astype(np.float32) + hold * y; z = np.clip(y - step * g, -limit, limit); a2 = (1 + (1 + 4 * a * a) ** .5) / 2; back = ((y - z) * (z - t)).sum() > 0
        if back: a2 = 1.; y = z.copy()
        else: y = z + (a - 1) / a2 * (z - t)
        t, a = z, a2
    return mid + nor * t[inv][:, None]

def coverage(P, Q, w, h):
    """Exact share of every pixel inside the outlines (P to Q are their pieces), by adding up signed areas."""
    out = np.zeros(h * (w + 2), np.float64)
    # cut at rows
    x0, y0, x1, y1 = P[:, 0].astype(np.float64), P[:, 1].astype(np.float64), Q[:, 0].astype(np.float64), Q[:, 1].astype(np.float64)
    keep = y0 != y1; x0, y0, x1, y1 = x0[keep], y0[keep], x1[keep], y1[keep]
    def cut(x0, y0, x1, y1, axis):
        a, b = (y0, y1) if axis else (x0, x1); lo, hi = np.minimum(a, b), np.maximum(a, b); f = np.floor(lo); n = np.maximum(np.ceil(hi) - f, 1).astype(np.int64)
        i = np.repeat(np.arange(len(a)), n); k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n); s, e = np.maximum(f[i] + k, lo[i]), np.minimum(f[i] + k + 1, hi[i]); d = (b - a)[i]; d = np.where(d == 0, 1, d)
        ts, te = (s - a[i]) / d, (e - a[i]) / d; flat = (b == a)[i]; ts, te = np.where(flat, 0, ts), np.where(flat, 1, te); swap = ts > te; ts, te = np.where(swap, te, ts), np.where(swap, ts, te)
        X0, Y0, DX, DY = x0[i], y0[i], (x1 - x0)[i], (y1 - y0)[i]; return X0 + DX * ts, Y0 + DY * ts, X0 + DX * te, Y0 + DY * te
    x0, y0, x1, y1 = cut(x0, y0, x1, y1, True); x0, y0, x1, y1 = cut(x0, y0, x1, y1, False)
    dy = y1 - y0; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; X, Y = np.floor(xm).astype(np.int64), np.floor(ym).astype(np.int64); ok = (Y >= 0) & (Y < h) & (dy != 0); X, Y, dy, xm = X[ok], Y[ok], dy[ok], xm[ok]; X = np.clip(X, 0, w); part = np.clip(X + 1 - xm, 0, 1)
    at = Y * (w + 2) + X; out = np.bincount(at, dy * part, h * (w + 2)) + np.bincount(at + 1, dy * (1 - part), h * (w + 2))
    return out.reshape(h, w + 2).cumsum(1)[:, :w]

def redraw(px, W, H, **k):
    """The picture (colours multiplied by alpha) in the size W x H."""
    c, rk = ranks(px); levels = range(1, len(c)); mid, nor, nx, pair = contours(rk, levels); t0 = time.time(); P = smooth(mid, nor, nx, pair, **k); t1 = time.time()
    # rounded pieces: four per step
    n = len(P); pv = np.empty(n, np.int32); pv[nx] = np.arange(n); A, B, C, D = P[pv], P, P[nx], P[nx[nx]]; pts = []
    for s in (0, .25, .5, .75, 1.): pts.append(.5 * (2 * B + (C - A) * s + (2 * A - 5 * B + 4 * C - D) * s * s + (3 * B - A - 3 * C + D) * s ** 3))
    sx, sy = W / px.shape[1], H / px.shape[0]; ends = np.cumsum([0] + [((rk >= k) != 0).sum() * 0 for k in levels])
    # which level a piece belongs to
    lev = np.searchsorted(LEV := np.cumsum(k_counts(rk, levels)), np.arange(n), side="right")
    col = c.copy(); prev = np.ones((H, W)); out = np.zeros((H, W, 4)); covs = prev; total = np.zeros((H, W))
    for i in range(len(c)):
        if i + 1 < len(c):
            s = lev == i; a = [p[s] * (sx, sy) for p in pts]; cov = np.clip(coverage(np.concatenate(a[:-1]), np.concatenate(a[1:]), W, H), 0, 1)
        else: cov = np.zeros((H, W))
        f = np.maximum(covs - cov, 0); out += f[:, :, None] * c[i]; total += f; covs = cov
    print("levels", len(c), "pieces", n, "smooth %.2f s, fill %.2f s" % (t1 - t0, time.time() - t1)); return np.clip(out / np.maximum(total, 1e-6)[:, :, None] + .5, 0, 255).astype(np.uint8)

def k_counts(rk, levels):
    q = np.pad(rk, 1); a, b = np.minimum(q[:, 1:], q[:, :-1]).ravel(), np.maximum(q[:, 1:], q[:, :-1]).ravel(); c, d = np.minimum(q[1:], q[:-1]).ravel(), np.maximum(q[1:], q[:-1]).ravel(); lo, hi = np.concatenate([a, c]), np.concatenate([b, d]); n = max(levels) + 2; diff = np.bincount(lo + 1, minlength=n + 1) - np.bincount(hi + 1, minlength=n + 1); return np.cumsum(diff)[1:n - 1]
