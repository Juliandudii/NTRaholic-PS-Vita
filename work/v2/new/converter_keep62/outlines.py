"""Widens the outlines of the game's sprites a little.

Unity cuts every sprite out along a net that runs closely around its drawing. The port shows smoothly scaled pictures, whose
soft edges need a few more pixels, or they would look cut off. The corners of the net are moved outwards here, never beyond the
sprite's own part of the picture and never so far that the net folds over itself. Only positions change, so the data files keep
their layout. The engine can do the same while the game runs (widen in engine/gfx.cpp), which costs the console far too much time.
"""
import struct

import numpy as np

F = np.float32


def _text(d, p):
    n, = struct.unpack_from("<I", d, p)
    return (p + 4 + n + 3) // 4 * 4


class Sprite:
    """The parts of a serialized sprite that matter here; at: place of its corners in the object, step: distance from one to the next."""

    def __init__(self, d):
        p = _text(d, 0)
        self.rect = np.frombuffer(d, F, 4, p); p += 16 + 8 + 16 + 4 + 8 + 4
        p += 4 + 24                                             # a flag (padded), number of the drawing data
        n, = struct.unpack_from("<I", d, p); p += 4
        for _ in range(n):
            p = _text(d, p)
        p += 12
        self.texture = struct.unpack_from("<iq", d, p); p += 24  # file and number; the second one is the alpha picture
        n, = struct.unpack_from("<I", d, p); p += 4
        for _ in range(n):
            p = _text(d, p + 12)
        n, = struct.unpack_from("<I", d, p); p += 4
        parts = [struct.unpack_from("<IIiI", d, p + 48 * i) for i in range(n)]; p += 48 * n
        n, = struct.unpack_from("<I", d, p); p += 4
        self.idx = np.concatenate([np.frombuffer(d, "<u2", c, p + b).astype(np.int64) + v for b, c, _, v in parts] or [np.zeros(0, np.int64)]); p += (n + 3) // 4 * 4
        self.count, n = struct.unpack_from("<II", d, p); p += 8
        chan = [struct.unpack_from("<4B", d, p + 4 * i) for i in range(n)]; p += 4 * n
        n, = struct.unpack_from("<I", d, p); p += 4
        size = {0: 4, 1: 2, 2: 1, 3: 1, 4: 2, 5: 2}; stream, offset, kind, dim = chan[0]
        if stream or kind or (dim & 15) != 3:
            raise ValueError("a sprite with corners of another kind")
        self.step = (max(o + (c & 15) * size.get(k, 4) for s, o, k, c in chan if s == 0 and c & 15) + 3) // 4 * 4
        self.at = p + offset; p += (n + 3) // 4 * 4
        n, = struct.unpack_from("<I", d, p); p += 4 + 64 * n
        self.part = np.frombuffer(d, F, 4, p); p += 16 + 8 + 8 + 4
        self.uv = np.frombuffer(d, F, 4, p)                     # pixels of the picture = position * uv[0] + uv[1], * uv[2] + uv[3]
        self.pos = np.ndarray((self.count, 2), F, d, self.at, (self.step, 4)).copy() if self.count else np.zeros((0, 2), F)


def _side(p, q, r):
    return (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0])


_ALONG = np.array([.03, .25, .5, .75, .97], F)


def _covered(at, tri, p, q, o):
    """For every edge p-q: does another triangle lie right beside it, in the direction o?"""
    s = (p[:, None] + (q - p)[:, None] * _ALONG[None, :, None] + o[:, None] * F(.3)).reshape(-1, 1, 2)
    a, b, c = (at[tri[:, k]][None] for k in range(3))
    u, v, w = _side(a, b, s), _side(b, c, s), _side(c, a, s)
    return (((u > 0) & (v > 0) & (w > 0)) | ((u < 0) & (v < 0) & (w < 0))).any(1).reshape(-1, 5).any(1)


def widen(s, rate):
    """New positions of the corners; None: this sprite stays as it is. rate: stored pixels per pixel of the game's picture."""
    n, t = s.count, s.uv; idx = s.idx[:len(s.idx) // 3 * 3]
    if n <= 4 or len(idx) < 3 or len(s.idx) > 2400 or not (t[0] > 0 and t[2] > 0):
        return None
    d = F(min(3.5, .5 + 1.2 / max(.3, rate))); uv = s.pos * t[[0, 2]] + t[[1, 3]]
    # corners at the same place count as one: the first of them
    near = (np.abs(uv[:, None] - uv[None]).sum(2) < F(.02)).argmax(1); same = np.arange(n)
    for i in range(n):
        if near[i] != i:
            same[i] = same[near[i]]
    tri = same[idx].reshape(-1, 3)
    # the rim: edges that belong to one triangle only
    a, b, c = tri.ravel(), np.roll(tri, -1, 1).ravel(), np.roll(tri, -2, 1).ravel()
    _, first, times = np.unique(np.minimum(a, b) << 16 | np.maximum(a, b), return_index=True, return_counts=True); k = first[times == 1]
    e0, e1, inner = np.minimum(a, b)[k], np.maximum(a, b)[k], c[k]
    # which way is out, for both edges of every corner of the rim
    p, q = uv[e0], uv[e1]; o = np.stack([q[:, 1] - p[:, 1], p[:, 0] - q[:, 0]], 1); l = np.sqrt((o * o).sum(1)); long = l >= F(1e-4)
    o = o / np.where(long, l, 1)[:, None]; o = np.where((((uv[inner] - p) * o).sum(1) > 0)[:, None], -o, o); hidden = _covered(uv, tri, p, q, o) if len(k) else long
    n1, n2, cnt = np.zeros((n, 2), F), np.zeros((n, 2), F), np.zeros(n, np.int64)
    for i in range(len(k)):
        if not long[i]:
            continue
        if hidden[i]:
            cnt[e0[i]] = cnt[e1[i]] = 3
            continue
        for v in (e0[i], e1[i]):
            (n2 if cnt[v] else n1)[v] = o[i]; cnt[v] = min(3, cnt[v] + 1)
    turn = F(-1) if _side(uv[tri[:, 0]], uv[tri[:, 1]], uv[tri[:, 2]]).sum() < 0 else F(1)
    go = (same == np.arange(n)) & (cnt == 2); by = np.ones(n, F); r, w = s.part, s.rect            # by: how much of the way a corner goes
    out = (n1 + n2) * (d / np.maximum(F(.35), 1 + (n1 * n2).sum(1)))[:, None]
    lo, hi = np.minimum(r[:2], uv) - 3, np.maximum(r[:2] + r[2:], uv) + 3; lo2, hi2 = np.minimum(w[:2], uv), np.maximum(w[:2] + w[2:], uv)
    apart = (e0[:, None] != e0[None]) & (e0[:, None] != e1[None]) & (e1[:, None] != e0[None]) & (e1[:, None] != e1[None])
    movable = (cnt[e0] == 2) | (cnt[e1] == 2); turn_no = 0
    while True:
        at = np.maximum(lo2, np.minimum(hi2, np.maximum(lo, np.minimum(hi, uv + out * by[:, None])))); at = np.where((go & (by > 0))[:, None], at, uv)
        if turn_no > 11:
            break
        bad = np.zeros(n, bool); bad[tri[_side(at[tri[:, 0]], at[tri[:, 1]], at[tri[:, 2]]) * turn < F(-.3)].ravel()] = True    # triangles turned over
        p, q = at[e0], at[e1]; x = np.stack([q[:, 1] - p[:, 1], p[:, 0] - q[:, 0]], 1); l = np.sqrt((x * x).sum(1)); ok = l > F(1e-4); x = x * (F(.2) / np.where(ok, l, 1))[:, None]
        x = np.where((_side(p, q, at[inner]) * _side(p, q, p + x) > 0)[:, None], -x, x); test = ok & movable & ((by[e0] > 0) | (by[e1] > 0))
        if test.any():                                          # now beside another part of the net
            hit = np.flatnonzero(test)[_covered(at, tri, p[test], q[test], x[test])]; bad[e0[hit]] = bad[e1[hit]] = True
        a0, a1, b0, b1 = p[:, None], q[:, None], p[None], q[None]; mn, mx = np.minimum(p, q), np.maximum(p, q)                   # edges that cross
        cross = apart & (mx[:, None] >= mn[None]).all(2) & (mx[None] >= mn[:, None]).all(2) & (_side(a0, a1, b0) * _side(a0, a1, b1) < 0) & (_side(b0, b1, a0) * _side(b0, b1, a1) < 0)
        hit = cross.any(1); bad[e0[hit]] = bad[e1[hit]] = True
        if not bad.any():
            break
        by = np.where(bad | (turn_no > 10), F(0) if turn_no > 1 else by * F(.5), by); turn_no += 1
    return s.pos + (at[same] - uv) / t[[0, 2]]


def moved(d, rate_of):
    """The changed bytes of a serialized sprite: place in the object and content, or None. rate_of: (number of the texture's file, its number) -> scale."""
    s = Sprite(d); rate = rate_of(s.texture); new = None if rate is None else widen(s, rate)
    if new is None:
        return None
    raw = bytearray(d[s.at:s.at + s.step * (s.count - 1) + 8]); np.ndarray((s.count, 2), F, raw, 0, (s.step, 4))[:] = new
    return s.at, bytes(raw)
