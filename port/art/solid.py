"""Round things in the view of the game's rooms. A figure is put together from simple solids, measured in centimetres, and looked at
from where the game looks: half sideways and from above, so that a line along the floor goes one pixel down for two to the side.
What comes out is flat: one dark line around it, two or three tones without soft edges, on the pixel grid of the sprites.

x runs along the railing (on the screen to the right and down), y away from the viewer (to the right and up), z upwards.
One centimetre along x or y is 1.933 pixels to the side, as measured in the game's washing machine and railing."""
import numpy as np
from sprite import Sheet, grown, shifted, BLACK

S = 1.933 * 2 ** .5; EYE = np.array([.75 ** .5 * .5 ** .5, -.75 ** .5 * .5 ** .5, .5]); RIGHT = np.array([.5 ** .5, .5 ** .5, 0.]); UP = np.cross(EYE, RIGHT) * -1
if UP[2] < 0: UP = -UP
LIGHT = -.5 * RIGHT + .62 * UP + .6 * EYE; LIGHT = LIGHT / np.linalg.norm(LIGHT)


def flat(p):
    """Where a point lies in the picture, in pixels, y downwards."""
    p = np.asarray(p, float); return np.stack([p @ RIGHT * S, -(p @ UP) * S], -1)


def turned(yaw=0, pitch=0, roll=0):
    """Turns a part: yaw to its left, pitch upwards, roll to its right; degrees."""
    a, b, c = np.radians([yaw, pitch, roll]); Z = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); Y = np.array([[np.cos(b), 0, -np.sin(b)], [0, 1, 0], [np.sin(b), 0, np.cos(b)]]); X = np.array([[1, 0, 0], [0, np.cos(c), -np.sin(c)], [0, np.sin(c), np.cos(c)]]); return Z @ Y @ X


def melt(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


# ---- the solids: each a function that tells how far points are from it
def egg(c, r, turn=None):
    c, r = np.array(c, float), np.array(r, float)
    def f(p):
        q = p - c
        if turn is not None: q = q @ turn
        a = np.sqrt(((q / r) ** 2).sum(-1)); b = np.sqrt(((q / (r * r)) ** 2).sum(-1)); return a * (a - 1) / np.maximum(b, 1e-6)
    return f


def limb(*way):
    """A round limb through points (x, y, z, radius)."""
    w = np.array(way, float)
    def f(p):
        d = None
        for a, b in zip(w, w[1:]):
            ab = b[:3] - a[:3]; t = np.clip(((p - a[:3]) @ ab) / max(1e-9, ab @ ab), 0, 1); e = np.linalg.norm(p - a[:3] - t[..., None] * ab, axis=-1) - (a[3] + (b[3] - a[3]) * t); d = e if d is None else np.minimum(d, e)
        return d
    return f


def bent(way, n=22):
    """A limb whose way is a smooth line through the given points (x, y, z, radius)."""
    w = np.array(way, float); out = []
    for i in range(len(w) - 1):
        a, b, c, d = w[max(0, i - 1)], w[i], w[i + 1], w[min(len(w) - 1, i + 2)]
        for t in np.linspace(0, 1, max(2, n // (len(w) - 1)), endpoint=False): out.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    out.append(w[-1]); return limb(*out)


def drum(c, low, top, h, turn=None):
    """A round body standing at c, `low` its radius below, `top` above, h high."""
    c = np.array(c, float); slope = 1 / np.hypot(1, (top - low) / h)
    def f(p):
        q = p - c
        if turn is not None: q = q @ turn
        r = np.hypot(q[..., 0], q[..., 1]); z = q[..., 2]; return np.maximum((r - (low + (top - low) * np.clip(z / h, 0, 1))) * slope, np.maximum(-z, z - h))
    return f


def block(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float); m, e = (lo + hi) / 2, (hi - lo) / 2
    def f(p):
        q = np.abs(p - m) - e; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0)
    return f


RAIL = block((-300, -5.95, -5.1), (300, 5.95, 0))                # what lies behind it isn't seen


def joined(k, *parts):
    def f(p):
        d = parts[0](p)
        for q in parts[1:]: d = melt(d, q(p), k)
        return d
    return f


def placed(f, at, turn=np.eye(3)):
    """A part made around its own middle, put to its place."""
    at = np.array(at, float); return lambda p: f((p - at) @ turn)


def without(f, g):
    return lambda p: np.maximum(f(p), -g(p))


class View:
    """What is seen of some parts: for every pixel the part, the place on it and the direction its surface looks to."""
    def __init__(self, w, h, at, parts, far=60, behind=None):
        """at: the pixel in which the point 0, 0, 0 lies. parts: distance functions, the first ones win where two are equally near. behind: something that hides them."""
        self.w, self.h = w, h; Y, X = np.mgrid[0:h, 0:w] + .5; x, y = (X - at[0]) / S, (Y - at[1]) / S; o = x[..., None] * RIGHT - y[..., None] * UP + EYE * far; o = o.reshape(-1, 3); n = len(o); t = np.zeros(n); live = np.arange(n); hit = np.zeros(n, bool)
        self.parts = parts; every = parts + [behind] if behind else parts; near = lambda p: np.min([f(p) for f in every], 0)
        for _ in range(140):
            d = near(o[live] - EYE * t[live, None]); t[live] += d * .8; done = d < .015; hit[live[done]] = True; live = live[~done & (t[live] < 2 * far)]
            if not len(live): break
        p = o - EYE * t[:, None]; self.p = p.reshape(h, w, 3); self.hit = hit.reshape(h, w); self.depth = np.where(hit, t, 1e3).reshape(h, w); which = np.full(n, -1); q = p[hit]; which[hit] = np.argmin([f(q) for f in every], 0); self.part = which.reshape(h, w)
        nrm = np.zeros((n, 3)); e = .05
        for k in range(3):
            u = np.zeros(3); u[k] = e; nrm[hit, k] = near(q + u) - near(q - u)
        nrm[hit] /= np.maximum(1e-9, np.linalg.norm(nrm[hit], axis=1))[:, None]; self.n = nrm.reshape(h, w, 3); self.lit = (self.n @ LIGHT) * self.hit; self.full = self.hit; self.hit = self.hit & (self.part < len(parts))

    def edges(self, jump=1.6, also=()):
        """Where one part lies in front of another one: the pixels right behind the edge. also: pairs of parts with a line between them in any case, and where (a function of the places, or None)."""
        d, m, k = self.depth, self.hit, self.part; o = np.zeros_like(m)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            e, n, j = np.roll(d, (dy, dx), (0, 1)), np.roll(m, (dy, dx), (0, 1)), np.roll(k, (dy, dx), (0, 1)); o |= m & n & (d - e > np.where(j == k, 3.2 * jump, jump))
            for a, b, where in also: o |= m & n & (k == a) & (j == b) & (True if where is None else where(self.p))
        return o


def calm(m, inside, times=1, least=5):
    """Takes single pixels out of an area and out of its gaps: hard, quiet borders."""
    for _ in range(times):
        c = sum(np.roll(m, s, (0, 1)).astype(int) for s in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))) + m; m = (c >= least) & inside
    return m
