"""Redraws flat drawn pictures (few colours, hard edges) from their outlines, in any size.

The figures and rooms of the game were drawn with a hard one-pixel pen. Enlarged, such lines show steps; reduced, they break up
into dots. Here the border between two colours becomes a curve: the smoothest one that still runs between the middles of all the
pixels it separates. A picture of any size is then filled exactly from these curves, with clean edges.

In a small picture a line would fade to grey, so thin dark lines get wider there: on the screen they are always about as strong.

The colours are ordered from transparent over light to dark. For every step of that order the pixels that are at least as dark
form one area; the areas lie inside each other, so what a colour covers is the difference between two of them.
"""
import numpy as np

MOST = 48                                                       # colours that count; rarer ones join the nearest of them
LIMIT = .48                                                     # how far a border may leave its place, in pixels of the original
ROUNDS = 150
WIDER = .9                                                      # how far a border may move so that a line stays strong enough


def _colours(px):
    """The colours in their order, the number of the colour of every pixel, and how much of the picture had to change for that."""
    v = px.reshape(-1, 4).astype(np.uint32)
    key, at, n = np.unique(v[:, 0] | v[:, 1] << 8 | v[:, 2] << 16 | v[:, 3] << 24, return_inverse=True, return_counts=True)
    c = np.stack([key & 255, key >> 8 & 255, key >> 16 & 255, key >> 24], 1).astype(np.float32)
    if len(c) > 4096:
        return None, None, 1.
    keep = np.sort(np.argsort(-n, kind="stable")[:MOST]); keep = keep[(n[keep] >= max(3, len(v) * 1e-5)) | (c[keep, 3] == 0)]
    if not len(keep):
        return None, None, 1.
    near = np.empty(len(c), np.int64); off = np.empty(len(c), np.float32)
    for i in range(0, len(c), 512):
        d = np.abs(c[i:i + 512, None] - c[keep][None]).max(2); near[i:i + 512] = d.argmin(1); off[i:i + 512] = d.min(1)
    lost = float(n[off > 24].sum()) / max(1, int(n[c[:, 3] > 0].sum())); c = c[keep]
    dark = c[:, :3] @ np.array([.299, .587, .114], np.float32) + 255 - c[:, 3]          # as it looks on white paper
    order = np.lexsort((-dark, c[:, 3] > 0)); place = np.empty(len(c), np.int32); place[order] = np.arange(len(c))
    return c[order], place[near][at.reshape(-1)].reshape(px.shape[:2]), lost


def _width(rank, count):
    """For every pixel how wide the area is that is at least as dark as it: 1, 2, 3 or (for more) 9 pixels."""
    out = np.full(rank.shape, 9, np.uint8); H, W = rank.shape
    for k in range(1, count):
        m = rank >= k; here = rank == k; left = here.copy()
        for n in (4, 3, 2):                                       # what a square of n x n pixels fits into is that wide
            s = np.pad(m.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0))); full = s[n:, n:] - s[:-n, n:] - s[n:, :-n] + s[:-n, :-n] == n * n; c = np.zeros((H, W), bool)
            for y in range(n):
                for x in range(n):
                    c[y:H - n + 1 + y, x:W - n + 1 + x] |= full
            if n == 4:
                left &= ~c
            else:
                out[left & c] = n; left &= ~c
        out[left] = 1
    return out


def _share(m):
    """How much of the 7 x 7 pixels around every pixel belongs to the area."""
    s = np.pad(np.pad(m.astype(np.float32), 3, "edge").cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return (s[7:, 7:] - s[:-7, 7:] - s[7:, :-7] + s[:-7, :-7]) / 49


def _follow(m):
    """The borders of one area, walked so that it lies on the left: middles, their direction towards the outside, the next one, and a number for the pair of pixels."""
    H, W = m.shape; thin = _share(m) < .5                        # where four pixels meet crosswise, the rarer kind stays joined
    vy, vx = np.nonzero(m[:, 1:] != m[:, :-1]); vx = vx + 1; gy, gx = np.nonzero(m[1:] != m[:-1]); gy = gy + 1; nv, nh = len(vy), len(gy)
    v = np.full((H + 1, W + 1), -1, np.int32); v[vy, vx] = np.arange(nv, dtype=np.int32); g = np.full((H + 1, W + 1), -1, np.int32); g[gy, gx] = nv + np.arange(nh, dtype=np.int32)
    west, north = m[vy, vx - 1], m[gy - 1, gx]; go = np.empty(nv + nh, np.int32)

    def step(which, y, x, fl, fr, left, on, right):              # y, x: the corner it arrives at; fl, fr: the two pixels ahead
        a, b = m[fl], m[fr]; go[which] = np.where(a & ~b, on, np.where(~a & ~b, left, np.where(a & b, right, np.where(thin[y, x], right, left))))

    s = np.nonzero(west)[0]; y, x = vy[s], vx[s]; step(s, y, x, (y - 1, x - 1), (y - 1, x), g[y, x - 1], v[y - 1, x], g[y, x])
    s = np.nonzero(~west)[0]; y, x = vy[s], vx[s]; step(s, y + 1, x, (y + 1, x), (y + 1, x - 1), g[y + 1, x], v[y + 1, x], g[y + 1, x - 1])
    s = np.nonzero(north)[0]; y, x = gy[s], gx[s]; step(nv + s, y, x + 1, (y - 1, x + 1), (y, x + 1), v[y - 1, x + 1], g[y, x + 1], v[y, x + 1])
    s = np.nonzero(~north)[0]; y, x = gy[s], gx[s]; step(nv + s, y, x, (y, x - 1), (y - 1, x - 1), v[y, x], g[y, x - 1], v[y - 1, x])
    X = np.concatenate([vx, gx + .5]).astype(np.float32) - 1; Y = np.concatenate([vy + .5, gy]).astype(np.float32) - 1
    out = np.concatenate([np.where(west, 1, -1), np.where(north, 1, -1)]).astype(np.float32); upright = np.zeros(nv + nh, bool); upright[:nv] = True
    a, b = np.concatenate([vy * W + vx - 1, (gy - 1) * W + gx]), np.concatenate([vy * W + vx, gy * W + gx]); dark = np.concatenate([west, north])
    return X, Y, out, upright, go, np.concatenate([vy.astype(np.int64) * W + vx, H * W + gy.astype(np.int64) * W + gx]), np.where(dark, a, b), np.where(dark, b, a)


def _rings(go):
    """An order in which every border follows its predecessor, and for each its own ring's first and last place."""
    n = len(go); low, jump, k = np.arange(n, dtype=np.int32), go, 1
    while k < n:
        a = np.minimum(low, low[jump]); same = np.array_equal(a, low); low, jump, k = a, jump[jump], k * 2
        if same and k > 4:
            break
    end = go == low; to = np.where(end, np.arange(n, dtype=np.int32), go); left = np.where(end, 0, 1).astype(np.int32)
    while True:
        more = left[to]
        if not more.any():
            break
        left = left + more; to = to[to]
    order = np.lexsort((-left, low)); first = np.nonzero(np.diff(low[order], prepend=-1))[0]; last = np.append(first[1:], n) - 1
    return order, first, last


class Outlines:
    def __init__(self, px, rim=0):
        """px: rows x columns x 4, colours multiplied by alpha; its outermost `rim` pixels are only there to tell how the outlines go on.
        usable is False for pictures that aren't flat."""
        self.h, self.w = px.shape[0] - 2 * rim, px.shape[1] - 2 * rim; self.colour, rank, lost = _colours(px); self.usable = self.colour is not None and lost < .004 and len(self.colour) > 1
        if not self.usable:
            return
        least = int(rank.min()); rank = np.pad(rank, 2); parts = [_follow(rank >= k) for k in range(1, len(self.colour))]; inner, outer = (np.concatenate([p[i] for p in parts]) for i in (6, 7))
        dark = self.colour[:, :3] @ np.array([.299, .587, .114], np.float32) + 255 - self.colour[:, 3]; r = rank.reshape(-1); self.strong = np.clip((dark[r[outer]] - dark[r[inner]] - 40) / 80, 0, 1)
        self.wide = _width(rank, len(self.colour)).reshape(-1)[inner].astype(np.float32); self.gap = _width(len(self.colour) - rank, len(self.colour) + 1).reshape(-1)[outer].astype(np.float32)
        if least > 0:                                             # nothing transparent: there is no outer border
            self.colour = self.colour[least:]
        self.count = [len(p[0]) for p in parts]; base = np.cumsum([0] + self.count)
        X, Y, out, up = (np.concatenate([p[i] for p in parts]) for i in range(4)); go = np.concatenate([p[4] + b for p, b in zip(parts, base)]); pair = np.concatenate([p[5] for p in parts])
        X -= 1 + rim; Y -= 1 + rim; order, a, b = _rings(go); X, Y, out, up, pair = X[order], Y[order], out[order], up[order], pair[order]; self.level = np.searchsorted(base, order, side="right") - 1
        self.a, self.b = a, b; self.X, self.Y = self._relax(X, Y, out, up, pair)
        self.strong, self.wide, self.gap = self.strong[order], self.wide[order], self.gap[order]; self.pair, self.out = pair, (np.where(up, out, 0), np.where(up, 0, out))

    def _next(self, v, k):
        """Every value's k-th neighbour in its ring."""
        o = np.empty_like(v); a, b, n = self.a, self.b, self.b - self.a + 1
        if k > 0:
            o[:-k] = v[k:]
            for i in range(k):
                o[b - i] = v[a + (k - 1 - i) % n]
        else:
            k = -k; o[k:] = v[:-k]
            for i in range(k):
                o[a + i] = v[b - (k - 1 - i) % n]
        return o

    def _relax(self, X, Y, out, up, pair):
        """Moves every border across itself until the outlines bend as little as possible; borders that several areas share move together."""
        _, one, at = np.unique(pair, return_index=True, return_inverse=True); at = at.reshape(-1); m = len(one); weight = 1 / np.bincount(at, minlength=m).astype(np.float32)
        t = np.zeros(m, np.float32); y, a, step, sx, sy = t.copy(), 1., 1 / 16.004, np.where(up, out, 0).astype(np.float32), np.where(up, 0, out).astype(np.float32)
        for _ in range(ROUNDS):
            s = y[at]; P, Q = X + s * sx, Y + s * sy; bend = [6 * v - 4 * (self._next(v, 1) + self._next(v, -1)) + self._next(v, 2) + self._next(v, -2) for v in (P, Q)]
            g = np.bincount(at, bend[0] * sx + bend[1] * sy, m).astype(np.float32) * weight + .004 * y; z = np.clip(y - step * g, -LIMIT, LIMIT)
            if float(((y - z) * (z - t)).sum()) > 0:
                a, y = 1., z.copy()
            else:
                b = (1 + (1 + 4 * a * a) ** .5) / 2; y = z + np.float32((a - 1) / b) * (z - t); a = b
            t = z
        return X + t[at] * sx, Y + t[at] * sy

    def _stronger(self, least):
        """The borders moved so that no dark line is thinner than `least`."""
        by = np.minimum(np.clip((least - self.wide) / 2, 0, WIDER), np.where(self.gap < 2, .15, np.where(self.gap < 3, .45, WIDER))) * self.strong
        if not by.any():
            return self.X, self.Y
        _, at = np.unique(self.pair, return_inverse=True); at = at.reshape(-1); n = np.bincount(at); same = lambda v: (np.bincount(at, v) / n)[at]
        for _ in range(3):                                        # no steps along a line; borders that several areas share stay together
            by = same(.5 * by + .25 * (self._next(by, 1) + self._next(by, -1)))
        x, y = self._next(self.Y, 1) - self._next(self.Y, -1), self._next(self.X, -1) - self._next(self.X, 1); s = np.where(x * self.out[0] + y * self.out[1] < 0, -1, 1) / np.maximum(np.hypot(x, y), 1e-6)
        x, y = same(x * s), same(y * s); s = by / np.maximum(np.hypot(x, y), .3); return (self.X + x * s).astype(np.float32), (self.Y + y * s).astype(np.float32)

    def draw(self, w, h, line=0):
        """The picture with w x h pixels, colours multiplied by alpha. line: how wide a dark line is at least, in these pixels."""
        fx, fy = w / self.w, h / self.h; n = 1 if max(fx, fy) < .7 else 2 if max(fx, fy) < 1.5 else 4; lines = []; X, Y = self._stronger(line / min(fx, fy))
        for v, f in ((X, fx), (Y, fy)):
            p, q, r = self._next(v, -1), self._next(v, 1), self._next(v, 2)
            lines.append([(v + .5 * s * (q - p + s * (2 * p - 5 * v + 4 * q - r + s * (3 * (v - q) + r - p)))) * f for s in np.arange(n + 1) / n])
        out, sum_, before = np.zeros((h, w, 4), np.float32), np.zeros((h, w), np.float32), np.ones((h, w), np.float32); steps = len(self.count)
        # the darkest colours lie inside the lighter ones
        names = self.colour if len(self.colour) == steps + 1 else np.vstack([np.zeros((steps + 1 - len(self.colour), 4), np.float32), self.colour])
        for i in range(steps + 1):
            inside = np.zeros((h, w), np.float32) if i == steps else _fill([p[self.level == i] for p in lines[0]], [p[self.level == i] for p in lines[1]], w, h)
            part = np.maximum(before - inside, 0); sum_ += part; before = inside
            if names[i].any():
                out += part[:, :, None] * names[i]
        out = np.clip(out / np.maximum(sum_, 1e-6)[:, :, None] + .5, 0, 255).astype(np.uint8); return np.minimum(out, out[:, :, 3:4])


def _cut(a, b, axis):
    """Splits lines from a to b at the whole numbers of one axis."""
    p, q = a[axis], b[axis]; lo, hi = np.minimum(p, q), np.maximum(p, q); f = np.floor(lo); n = np.maximum(np.ceil(hi) - f, 1).astype(np.int64)
    if n.max(initial=1) == 1:
        return a, b
    i = np.repeat(np.arange(len(p)), n); k = np.arange(len(i)) - np.repeat(np.cumsum(n) - n, n); s, e = np.maximum(f[i] + k, lo[i]), np.minimum(f[i] + k + 1, hi[i]); d = (q - p)[i]; flat = d == 0; d = np.where(flat, 1, d)
    s, e = np.where(flat, 0, (s - p[i]) / d), np.where(flat, 1, (e - p[i]) / d); s, e = np.where(d < 0, e, s), np.where(d < 0, s, e)
    return [v[i] + (u - v)[i] * s for v, u in zip(a, b)], [v[i] + (u - v)[i] * e for v, u in zip(a, b)]


def _fill(px, py, w, h):
    """The exact share of every pixel that lies inside the closed lines."""
    a = [np.concatenate(px[:-1]).astype(np.float64), np.concatenate(py[:-1]).astype(np.float64)]; b = [np.concatenate(px[1:]).astype(np.float64), np.concatenate(py[1:]).astype(np.float64)]
    k = a[1] != b[1]; a, b = [v[k] for v in a], [v[k] for v in b]; a, b = _cut(a, b, 1); a, b = _cut(a, b, 0)
    dy = b[1] - a[1]; xm = (a[0] + b[0]) / 2; y = np.floor((a[1] + b[1]) / 2).astype(np.int64); k = (y >= 0) & (y < h); dy, xm, y = dy[k], xm[k], y[k]; x = np.clip(np.floor(xm).astype(np.int64), 0, w); part = np.clip(x + 1 - xm, 0, 1)
    if not len(y):
        return np.zeros((h, w), np.float32)
    top, low = int(y.min()), int(y.max()) + 1; at = (y - top) * (w + 2) + x; n = (low - top) * (w + 2)
    out = np.zeros((h, w), np.float32); out[top:low] = np.clip((np.bincount(at, dy * part, n) + np.bincount(at + 1, dy * (1 - part), n)).reshape(low - top, w + 2).cumsum(1)[:, :w], 0, 1); return out
