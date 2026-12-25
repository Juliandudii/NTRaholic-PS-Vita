"""Draws whole places the way the rooms of the game are seen: from above and half sideways, a line along the ground goes one pixel
down for two to the side. A place is described in centimetres and painted from the back to the front with flat tones and thin lines.

x runs down to the right, y down to the left, z upwards. Every pixel holds the number of a material; what colour a material has
follows from the time of day, so one drawing gives the morning, the noon, the evening and the night."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "converter"))
import redraw

ALONG, DOWN, UP = 1.93, .965, 2.36                                # pixels of the game's sprites on the balcony for one centimetre: to the side, down, and upwards
LOOKS = 4                                                         # morning, noon, evening, night


def rgb(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def mood(c, look, lit=0.0, warm=1.0, tint=1.0):
    """A colour of the morning at another time of day. lit: how much of a lamp's light falls on it in the evening and at night, warm: how yellow that light is, tint: how much of the low sun's gold it takes."""
    c = np.array(c, float); bright = float(c @ (.299, .587, .114)) / 255; s = np.clip((bright - .25) / .5, 0, 1); s = s * s * (3 - 2 * s)
    if look == 0:
        return c
    if look == 1:                                                 # low sun: some gold in the light, a little violet in the shade
        g = c * (np.array([.90, .80, .80]) * (1 - s) + np.array([1.02, .925, .765]) * s) + np.array([8, 3, 4]) * (1 - s); return c + (g - c) * tint
    dark = c * np.array([.43, .43, .60]) + np.array([12, 11, 26]) + np.array([18, 6, 4]) * s if look == 2 else c * np.array([.23, .27, .44]) + np.array([9, 11, 24])
    lamp = c * (1 - warm * np.array([.02, .13, .32])) + np.array([8, 3, 0]) * warm; return dark * (1 - lit) + lamp * lit


HAZE = [np.array(v, float) for v in ((222, 231, 236), (238, 220, 192), (118, 110, 150), (52, 63, 98))]   # what everything far away fades to


class Tones:
    """The materials: name -> number, and their colours at the four times of day."""
    def __init__(self):
        self.names, self.table = {}, []

    def add(self, name, day, *others, lit=0.0, warm=1.0, tint=1.0):
        """others: colours for noon, evening and night where the usual change doesn't fit; None: the usual one."""
        c = rgb(day) if isinstance(day, str) else tuple(day); row = [np.array(c, float)]
        for look in (1, 2, 3):
            o = others[look - 1] if len(others) >= look else None; row.append(np.array(rgb(o), float) if o else mood(c, look, lit, warm, tint))
        self.names[name] = len(self.table); self.table.append([np.clip(v, 0, 255) for v in row]); return self.names[name]

    def family(self, name, day, shade=(.70, .72, .84), lit=(.35, .62, .88), warm=1.0, tint=1.0):
        """A material of the ground: also in the shade of something (name_s), in the light of a lamp, weak to strong (name_1 to name_3), and both: by day in the shade, at night in the light (name_4 to name_6)."""
        c = np.array(rgb(day), float); self.add(name, c, tint=tint); self.add(name + "_s", c * np.array(shade), tint=tint); [self.add(f"{name}_{i + 1}", c, lit=v, warm=warm, tint=tint) for i, v in enumerate(lit)]
        for i in (1, 2, 3): s, l = self.table[self.names[name + "_s"]], self.table[self.names[f"{name}_{i}"]]; self.names[f"{name}_{i + 3}"] = len(self.table); self.table.append(s[:2] + l[2:])
        return self.names[name]

    def far(self, name, haze):
        """The same material further away: paler, by this share of the haze. Windows with light keep theirs at night."""
        n = f"{name}@{round(haze * 100)}"
        if n not in self.names:
            row = self.table[self.names[name]]; k = [haze, haze, haze * (.35 if name.startswith(("warm", "cur", "bulb")) and not name.startswith("curt") else .8), haze * (.3 if name.startswith(("warm", "cur", "bulb")) and not name.startswith("curt") else .8)]; self.names[n] = len(self.table); self.table.append([c + (h - c) * q for c, h, q in zip(row, HAZE, k)])
        return self.names[n]

    def __getitem__(self, name):
        return self.names[name]

    def colours(self, look):
        return np.array([t[look] for t in self.table], np.float32)


class Land:
    def __init__(self, tones, box, k=1.0, fill=None):
        """box: the part of the picture that is painted, in pixels of the sprites (left, top, right, bottom), counted from where x = y = z = 0 lies; k: how large they are drawn."""
        self.t, self.k = tones, k; self.ox, self.oy = int(np.floor(box[0] * k)), int(np.floor(box[1] * k)); self.w, self.h = int(np.ceil(box[2] * k)) - self.ox, int(np.ceil(box[3] * k)) - self.oy
        self.px = np.zeros((self.h, self.w), np.uint16); self.haze = 0.0
        if fill: self.px[:] = tones[fill]

    def tone(self, name):
        return self.t.far(name, self.haze) if self.haze else self.t[name]

    # ---- where things lie
    def at(self, x, y, z=0.0):
        return ((x - y) * ALONG * self.k - self.ox, ((x + y) * DOWN - z * UP) * self.k - self.oy)

    def mask(self, pts):
        """The pixels whose middle lies inside: their place in the picture and which of them."""
        p = np.asarray(pts, float); x0, x1 = max(0, int(np.floor(p[:, 0].min() - .5))), min(self.w, int(np.ceil(p[:, 0].max() + .5))); y0, y1 = max(0, int(np.floor(p[:, 1].min() - .5))), min(self.h, int(np.ceil(p[:, 1].max() + .5)))
        if x1 <= x0 or y1 <= y0:
            return None
        Y = np.arange(y0, y1)[:, None] + .5; X = np.arange(x0, x1)[None] + .5; m = np.zeros((y1 - y0, x1 - x0), bool); q = np.roll(p, -1, 0)
        for (ax, ay), (bx, by) in zip(p, q):
            if ay != by:
                r = (Y >= min(ay, by)) & (Y < max(ay, by)); m ^= r & (X < ax + (Y - ay) * (bx - ax) / (by - ay))
        return (slice(y0, y1), slice(x0, x1)), m

    def fill2(self, pts, tone):
        """An area given in pixels."""
        r = self.mask(pts)
        if r is not None:
            self.px[r[0]][r[1]] = self.tone(tone)
        return r

    def face(self, pts, tone, pen=None):
        """An area of the place, given by its corners in centimetres."""
        p = [self.at(*q) for q in pts]; r = self.fill2(p, tone)
        if pen: self.lines(pts + [pts[0]], pen)
        return r

    def change(self, pts, to, flat=False):
        """The light on what is already painted there: every material becomes its relative with this ending, if it has one."""
        r = self.mask(pts if flat else [self.at(*q) for q in pts])
        if r is None:
            return
        a = self.px[r[0]]; a[r[1]] = self.kin(to)[a[r[1]]]

    def kin(self, to):
        """Which tone every tone becomes in the shade (_s) or in a lamp's light (_1 to _3)."""
        o = np.arange(len(self.t.table), dtype=np.uint16); END = ("_s", "_1", "_2", "_3", "_4", "_5", "_6")
        for full, i in list(self.t.names.items()):
            n, _, far = full.partition("@"); has = n[-2:] if n[-2:] in END else ""; base = n[:-2] if has else n; dim = has in ("_s", "_4", "_5", "_6"); lamp = (int(has[1]) - 1) % 3 + 1 if has and has != "_s" else 0
            if to == "_s": dim = True
            else: lamp = max(lamp, int(to[1]))
            end = f"_{lamp + 3 * dim}" if lamp else "_s" if dim else ""
            if base + end in self.t.names: o[i] = self.t.far(base + end, int(far) / 100) if far else self.t.names[base + end]
        return o

    def lines(self, pts, tone):
        for a, b in zip(pts, pts[1:]):
            self.line2(self.at(*a), self.at(*b), tone)

    def line2(self, a, b, tone):
        """One pixel wide, one pixel for each step of its longer side."""
        (ax, ay), (bx, by) = a, b; v = self.tone(tone)
        if abs(bx - ax) >= abs(by - ay):
            if ax > bx: ax, ay, bx, by = bx, by, ax, ay
            x = np.arange(int(np.floor(ax)), int(np.floor(bx)) + 1); y = np.floor(ay + (np.clip(x + .5, ax, bx) - ax) * (by - ay) / max(1e-9, bx - ax)).astype(int)
        else:
            if ay > by: ax, ay, bx, by = bx, by, ax, ay
            y = np.arange(int(np.floor(ay)), int(np.floor(by)) + 1); x = np.floor(ax + (np.clip(y + .5, ay, by) - ay) * (bx - ax) / max(1e-9, by - ay)).astype(int)
        ok = (x >= 0) & (x < self.w) & (y >= 0) & (y < self.h); self.px[y[ok], x[ok]] = v

    def stamp(self, o, x, y, z=0.0, mirrored=False):
        """Another small drawing (numbers of materials, 0: nothing), its foot at this place. o: the numbers and the pixel that is its foot."""
        a, (fx, fy) = o; a = a[:, ::-1] if mirrored else a; fx = a.shape[1] - fx if mirrored else fx; X, Y = self.at(x, y, z); X, Y = int(round(X - fx)), int(round(Y - fy)); x0, y0 = max(0, X), max(0, Y); x1, y1 = min(self.w, X + a.shape[1]), min(self.h, Y + a.shape[0])
        if x1 > x0 and y1 > y0:
            q = a[y0 - Y:y1 - Y, x0 - X:x1 - X]; m = q > 0; self.px[y0:y1, x0:x1][m] = q[m]

    # ---- solids
    def box(self, x0, x1, y0, y1, z0, z1, top, left, right, pen="pen", edge=None):
        """left: the side that looks down to the left, right: the one that looks down to the right. edge: the colour of the three inner edges."""
        if top: self.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top)
        if left: self.face([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], left)
        if right: self.face([(x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (x1, y0, z0)], right)
        if pen:
            self.lines([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], edge or pen); self.lines([(x1, y1, z1), (x1, y1, z0)], edge or pen); self.lines([(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], pen)

    def prism(self, profile, y0, y1, side, tops, pen="pen", along="x"):
        """An outline in the upright plane along x (points x, z, clockwise from its lower left), pulled from y0 to y1. tops: the tone of each of its edges, None: not seen."""
        q = profile + [profile[0]]; put = (lambda a, y, z: (a, y, z)) if along == "x" else (lambda a, y, z: (y, a, z))
        for (a, b), (c, d), tone in zip(q, q[1:], tops):
            if tone: self.face([put(a, y0, b), put(c, y0, d), put(c, y1, d), put(a, y1, b)], tone, pen)
        self.face([put(a, y1, b) for a, b in profile], side, pen)


# ---- from a painted place to pictures of any size
PART = 486                                                        # so many pixels of the painted place at a time: this gives whole numbers for all sizes 1.5 apart


def _part(a):
    px, tones, w, h, rim, line = a; return shrunk(px, tones, w, h, rim, line)


def sized(px, tones, k, line=.8, rim=8, pool=None):
    """A whole painted place (with `rim` more pixels on every side) k times as large: looks x h x w x 3. Its width and height are multiples of PART."""
    H, W = (px.shape[0] - 2 * rim) // PART, (px.shape[1] - 2 * rim) // PART; n = round(PART * k); jobs = [(px[j * PART:(j + 1) * PART + 2 * rim, i * PART:(i + 1) * PART + 2 * rim], tones, n, n, rim, line) for j in range(H) for i in range(W)]; out = np.zeros((LOOKS, H * n, W * n, 3), np.uint8)
    for i, r in enumerate((pool.imap if pool else map)(_part, jobs)): j = i // W; i %= W; out[:, j * n:(j + 1) * n, i * n:(i + 1) * n] = np.clip(r + .5, 0, 255)
    return out


def shrunk(px, tones, w, h, rim, line=.8):
    """The picture (with `rim` pixels around it that only tell how its lines go on) with w x h pixels, at all times of day: looks x h x w x 3."""
    used = np.unique(px); day = tones.colours(0)[used]; dark = day @ np.array([.299, .587, .114], np.float32); order = np.argsort(-dark, kind="stable"); rank = np.empty(len(tones.table), np.int32); rank[used[order]] = np.arange(len(used))
    if len(used) == 1:
        return np.stack([np.broadcast_to(tones.colours(l)[used[0]], (h, w, 3)) for l in range(LOOKS)]).astype(np.float32)
    # the borders are found by numbers and not by colours, because two materials may look the same in the morning and not at night: the numbers go in as greys as bright as the materials, each one its own
    r = rank[px]; grey = np.clip(np.round(dark[order]), 0, 255).astype(int)
    for i in range(1, len(grey)): grey[i] = min(grey[i], grey[i - 1] - 1)
    if grey[-1] < 0:
        grey[-1] = 0
        for i in range(len(grey) - 2, -1, -1): grey[i] = max(grey[i], grey[i + 1] + 1)
    a = np.dstack([grey.astype(np.uint8)[r]] * 3 + [np.full(px.shape, 255, np.uint8)]); most = redraw.MOST; redraw.MOST = 250
    try: o = redraw.Outlines(a, rim)
    finally: redraw.MOST = most
    if not o.usable:
        raise RuntimeError("not flat")
    left = [int(np.argmin(np.abs(grey - c[0]))) for c in o.colour]; fx, fy = w / o.w, h / o.h; n = 1 if max(fx, fy) < .7 else 2 if max(fx, fy) < 1.5 else 4; lines = []; X, Y = o._stronger(line / min(fx, fy))  # left: tones with a point or two only have joined a neighbour
    for v, f in ((X, fx), (Y, fy)):
        p, q, s2 = o._next(v, -1), o._next(v, 1), o._next(v, 2); lines.append([(v + .5 * s * (q - p + s * (2 * p - 5 * v + 4 * q - s2 + s * (3 * (v - q) + s2 - p)))) * f for s in np.arange(n + 1) / n])
    col = np.concatenate([tones.colours(l)[used[order]][left] for l in range(LOOKS)], 1); out, sum_, before = np.zeros((h, w, 3 * LOOKS), np.float32), np.zeros((h, w), np.float32), np.ones((h, w), np.float32); steps = len(o.count)
    for i in range(steps + 1):
        inside = np.zeros((h, w), np.float32) if i == steps else redraw._fill([p[o.level == i] for p in lines[0]], [p[o.level == i] for p in lines[1]], w, h); part = np.maximum(before - inside, 0); sum_ += part; before = inside; m = part > 0
        out[m] += part[m][:, None] * col[i]
    return (out / np.maximum(sum_, 1e-6)[:, :, None]).reshape(h, w, LOOKS, 3).transpose(2, 0, 1, 3)
