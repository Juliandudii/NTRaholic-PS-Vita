"""What houses, gardens and streets are made of, drawn into a Land: walls with windows, tiled roofs, stairs, railings, trees, hedges,
lamps. All sizes in centimetres. Nothing here knows where it will stand."""
import numpy as np
from land import Land


class Place(Land):
    # ---- flat areas on the three planes one can see
    def on_z(self, z, x0, x1, y0, y1, tone, pen=None):
        self.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], tone, pen)

    def on_y(self, y, x0, x1, z0, z1, tone, pen=None):
        """On a wall that looks down to the left."""
        self.face([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], tone, pen)

    def on_x(self, x, y0, y1, z0, z1, tone, pen=None):
        """On a wall that looks down to the right."""
        self.face([(x, y0, z1), (x, y1, z1), (x, y1, z0), (x, y0, z0)], tone, pen)

    def on(self, side, at, a0, a1, z0, z1, tone, pen=None):
        (self.on_y if side == "y" else self.on_x)(at, a0, a1, z0, z1, tone, pen)

    def ring(self, c, r, plane="z", squash=1.0, n=40, turn=0.0):
        """The corners of a circle around c."""
        a = np.linspace(0, 2 * np.pi, n, endpoint=False) + turn; u, v = np.cos(a) * r, np.sin(a) * r * squash; x, y, z = c
        return [(x + p, y + q, z) for p, q in zip(u, v)] if plane == "z" else [(x + p, y, z + q) for p, q in zip(u, v)] if plane == "y" else [(x, y + p, z + q) for p, q in zip(u, v)]

    def pool(self, c, sizes, plane="z", squash=1.0):
        """Lamp light on a plane, in steps with hard edges: weak outside, strong inside."""
        for r, to in zip(sizes, ("_1", "_2", "_3")):
            if r: self.change(self.ring(c, r, plane, squash), to)

    def shade(self, x0, x1, y0, y1, h, run=.42):
        """The shade a thing with this ground and height throws on the ground: down to the right, because the light comes from the upper left."""
        d = h * run; self.change([(x0, y1, 0), (x0, y0, 0), (x0 + d, y0, 0), (x1 + d, y0, 0), (x1 + d, y1, 0)], "_s")

    def seen(self, x, y, up, wide, down=0):
        """Whether something with its foot at this place, so high and so wide (pixels of the sprites), can be in the picture at all."""
        a, b = self.at(x, y); k = self.k; return a + wide * k > 0 and a - wide * k < self.w and b + down * k > 0 and b - up * k < self.h

    # ---- textures: few, large and flat
    def sown(self, pts, tone, n, seed, size=(5, 2), z=0.0, only=None):
        """Short strokes scattered over an area of the ground, only on the tones `only`."""
        rs = np.random.RandomState(seed); p = np.array(pts, float); x = rs.uniform(p[:, 0].min(), p[:, 0].max(), n); y = rs.uniform(p[:, 1].min(), p[:, 1].max(), n); w, h = max(1, round(size[0] * self.k)), max(1, round(size[1] * self.k)); ok = None if only is None else [self.tone(o) for o in only]; v = self.tone(tone)
        for a, b in zip(x, y):
            X, Y = self.at(a, b, z); X, Y = int(X), int(Y)
            if 0 <= X < self.w - w and 0 <= Y < self.h - h:
                q = self.px[Y:Y + h, X:X + w]; q[np.isin(q, ok) if ok else np.ones(q.shape, bool)] = v

    def tufts(self, pts, tones, n, seed, only):
        """Grass: little fans of two or three blades."""
        rs = np.random.RandomState(seed); p = np.array(pts, float); k = self.k; ok = [self.tone(o) for o in only]
        for a, b, c in zip(rs.uniform(p[:, 0].min(), p[:, 0].max(), n), rs.uniform(p[:, 1].min(), p[:, 1].max(), n), rs.randint(0, len(tones), n)):
            X, Y = self.at(a, b); X, Y = int(X), int(Y)
            if not (12 < X < self.w - 12 and 12 < Y < self.h - 12) or self.px[Y, X] not in ok: continue
            m = .8 + .5 * ((X * 7 + Y * 13) % 5) / 4
            for dx, dy in ((-6, -6), (-1, -10), (5, -7)): self.line2((X + dx * .3 * k, Y), (X + dx * m * k, Y + dy * m * k), tones[c])

    def slabs(self, x0, x1, y0, y1, dx, dy, tone, seam, z=0.0, shift=0.0):
        """Paving: stones of dx by dy, every second row moved by `shift`."""
        self.on_z(z, x0, x1, y0, y1, tone); y = y0; row = 0
        while y < y1 - .1:
            e = min(y1, y + dy); x = x0 + (dx * shift if row & 1 else 0)
            while x < x1:
                if x > x0: self.lines([(x, y, z), (x, e, z)], seam)
                x += dx
            if y > y0: self.lines([(x0, y, z), (x1, y, z)], seam)
            y += dy; row += 1

    # ---- houses
    def window(self, side, at, a0, a1, z0, z1, panes=2, glass="glass", light="glass_l", frame="frame", curtain=None, sill=True, split=None):
        """A window with its frame. The upper part of the glass mirrors the sky."""
        self.on(side, at, a0, a1, z0, z1, frame, "pen"); f = 5; w = (a1 - a0 - f) / panes
        for i in range(panes):
            p, q = a0 + f + i * w, a0 + (i + 1) * w; self.on(side, at, p, q, z0 + f, z1 - f, glass); m = z0 + (z1 - z0) * (.55 if split is None else split); self.on(side, at, p, q, m, z1 - f, light)
            if curtain: c = (q - p) * .38; self.on(side, at, p, p + c, z0 + f, z1 - f, curtain); self.on(side, at, p + c * .45, p + c * .62, z0 + f, z1 - f, curtain + "_d")
        if sill: self.ledge(side, at, a0 - 5, a1 + 5, z0 - 5, z0, 8)

    def ledge(self, side, at, a0, a1, z0, z1, out, tone="trim"):
        if side == "y": self.box(a0, a1, at, at + out, z0, z1, tone, tone + "_l", tone + "_d")
        else: self.box(at, at + out, a0, a1, z0, z1, tone, tone + "_l", tone + "_d")

    def door(self, side, at, a0, a1, h, tone="door", z=0.0, pane=True):
        self.on(side, at, a0 - 6, a1 + 6, z, z + h + 6, "frame", "pen"); self.on(side, at, a0, a1, z + 2, z + h, tone, "pen"); m = (a0 + a1) / 2
        if pane: self.on(side, at, m - 7, m + 7, z + h * .42, z + h * .88, "glass_l", "pen")
        self.on(side, at, a1 - 15, a1 - 10, z + h * .40, z + h * .55, "steel_l", "pen")

    def tiled(self, eave, ridge, n, tone, line, off=46):
        """A roof area between two edges (each two points): `n` courses, their tiles as short notches in every second place."""
        (a, b), (c, d) = [np.array(e, float) for e in (eave, ridge)]; self.face([tuple(a), tuple(b), tuple(d), tuple(c)], tone); wide = np.linalg.norm(b - a); n = n or max(3, round(np.linalg.norm((c + d) / 2 - (a + b) / 2) / 34))
        for i in range(n):
            p, q, r, s = a + (c - a) * i / n, b + (d - b) * i / n, a + (c - a) * (i + 1) / n, b + (d - b) * (i + 1) / n
            if i: self.lines([tuple(p), tuple(q)], line)
            m = max(1, int(wide / off))
            for j in range(m + 1):
                t = (j + (.5 if i & 1 else 0)) / m
                if 0 < t < 1:
                    u, v = p + (q - p) * t, r + (s - r) * t; l = np.linalg.norm(q - p) / max(1e-6, wide); u2 = a + (b - a) * t + (c - a) * i / n; v2 = a + (b - a) * t + (c - a) * (i + 1) / n
                    if self._between(u2, p, q) and self._between(v2, r, s): self.lines([tuple(u2), tuple(v2)], line)
        self.lines([tuple(a), tuple(b), tuple(d), tuple(c), tuple(a)], "pen")

    @staticmethod
    def _between(p, a, b):
        d = b - a; n = d @ d; return n < 1e-9 or -1e-6 <= (p - a) @ d / n <= 1 + 1e-6

    def gable_roof(self, x0, x1, y0, y1, z, up, tone, wall, along="x", over=35, courses=0, end=30):
        """A roof with two slopes; its ridge runs along x or y. wall: the tone of the triangle under it."""
        T = lambda *p: p if along == "x" else (p[1], p[0], p[2])
        a0, a1, b0, b1 = (x0, x1, y0, y1) if along == "x" else (y0, y1, x0, x1); m = (b0 + b1) / 2; drop = up * over / ((b1 - b0) / 2); th = 9
        near, far = T(a1, b1, z), T(a1, b0, z)
        if along == "x": self.face([(x1, y0, z), (x1, m, z + up), (x1, y1, z)], wall + "_d", "pen")
        else: self.face([(x0, y1, z), (m, y1, z + up), (x1, y1, z)], wall, "pen")
        A0, A1 = a0 - end, a1 + end; hi, lo = z + up + th, z - drop + th
        self.tiled((T(A0, b0 - over, lo), T(A1, b0 - over, lo)), (T(A0, m, hi), T(A1, m, hi)), courses, tone + "_b", tone + "_n")
        self.tiled((T(A0, b1 + over, lo), T(A1, b1 + over, lo)), (T(A0, m, hi), T(A1, m, hi)), courses, tone if along == "x" else tone + "_d", tone + ("_n" if along == "x" else "_m"))
        # its thickness: along the eave and at the end one sees
        e = [T(A0, b1 + over, lo), T(A1, b1 + over, lo), T(A1, b1 + over, lo - th), T(A0, b1 + over, lo - th)]; self.face(e, "gutter" if along == "x" else "gutter_d", "pen")
        for p, q in (((b1 + over, lo), (m, hi)), ((m, hi), (b0 - over, lo))): self.face([T(A1, p[0], p[1]), T(A1, q[0], q[1]), T(A1, q[0], q[1] - th), T(A1, p[0], p[1] - th)], "trim_d" if along == "x" else "trim_l", "pen")
        self.cap(T(A0, m, hi), T(A1, m, hi), tone)

    def hip_roof(self, x0, x1, y0, y1, z, up, tone, over=38, courses=0):
        x0, x1, y0, y1 = x0 - over, x1 + over, y0 - over, y1 + over; w, d = x1 - x0, y1 - y0; th = 9; lo, hi = z + 2, z + 2 + up; i = min(w, d) / 2
        r0, r1 = ((x0 + i, (y0 + y1) / 2, hi), (x1 - i, (y0 + y1) / 2, hi)) if w >= d else (((x0 + x1) / 2, y0 + i, hi), ((x0 + x1) / 2, y1 - i, hi)); far, near = (r0, r1)
        N = [(x0, y0, lo), (x1, y0, lo), (x1, y1, lo), (x0, y1, lo)]
        if w >= d: faces = [((N[0], N[1]), (r0, r1), "_b"), ((N[3], N[0]), (r0, r0), "_b"), ((N[3], N[2]), (r0, r1), ""), ((N[1], N[2]), (r1, r1), "_d")]
        else: faces = [((N[0], N[1]), (r0, r0), "_b"), ((N[0], N[3]), (r0, r1), "_b"), ((N[3], N[2]), (r1, r1), ""), ((N[1], N[2]), (r0, r1), "_d")]
        for e, r, s in faces: self.tiled(e, r, courses, tone + s, tone + ("_m" if s == "_d" else "_n"))
        self.face([N[3], N[2], (x1, y1, lo - th), (x0, y1, lo - th)], "gutter", "pen"); self.face([N[1], N[2], (x1, y1, lo - th), (x1, y0, lo - th)], "gutter_d", "pen")
        for a, b in ((r0, N[0]), (r1, N[1]) if w >= d else (r0, N[1]), (r1, N[2]), (r0, N[3]) if w >= d else (r1, N[3])): self.cap(b, a, tone, .7)
        self.cap(r0, r1, tone)

    def cap(self, a, b, tone, k=1.0):
        """The row of round tiles along a ridge."""
        a, b = np.array(a, float), np.array(b, float); u = np.array([0, 0, 7 * k]); (ax, ay), (bx, by) = self.at(*a), self.at(*b); d = np.array([bx - ax, by - ay]); l = np.hypot(*d)
        if l < 2: return
        n = np.array([-d[1], d[0]]) / l * 5 * k * self.k; p = [(ax + n[0], ay + n[1]), (bx + n[0], by + n[1]), (bx - n[0], by - n[1]), (ax - n[0], ay - n[1])]; self.fill2(p, tone + "_c")
        for q, r in zip(p, p[1:] + p[:1]): self.line2(q, r, "pen")

    def house(self, x0, x1, y0, y1, h, wall, base=None, storeys=2):
        """The two walls one sees, with a plinth and a band between the storeys."""
        self.on_y(y1, x0, x1, 0, h, wall, "pen"); self.on_x(x1, y0, y1, 0, h, wall + "_d", "pen"); self.on_y(y1, x0, x1, 0, 22, "plinth", "pen"); self.on_x(x1, y0, y1, 0, 22, "plinth_d", "pen")

    def pipe(self, side, at, a, z0, z1, r=5, tone="trim"):
        self.on(side, at, a - r, a + r, z0, z1, tone + ("_l" if side == "y" else "_d"), "pen")

    def cooler(self, x, y, z=0.0, side="y"):
        """The outdoor unit of an air conditioner."""
        w, d, h = 78, 30, 58
        if side == "y": self.box(x, x + w, y, y + d, z + 6, z + h, "white", "white_l", "white_d"); c = (x + w * .38, y + d, z + h * .52); self.face(self.ring(c, 20, "y"), "steel_d", "pen"); self.face(self.ring(c, 6, "y"), "white_d", "pen"); [self.lines([(x + w * .78, y + d, z + q), (x + w * .94, y + d, z + q)], "steel_d") for q in (22, 30, 38, 46)]
        else: self.box(x, x + d, y, y + w, z + 6, z + h, "white", "white_l", "white_d"); c = (x + d, y + w * .55, z + h * .52); self.face(self.ring(c, 20, "x"), "steel_d", "pen"); self.face(self.ring(c, 6, "x"), "white_d", "pen")

    # ---- metal
    def rail(self, pts, h=90, gap=11, top="iron", bar="iron_d", posts=True):
        """A railing of upright bars along points (x, y, z)."""
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.hypot(*(b - a)[:2]) / gap)); u = np.array([0, 0, h]); f = np.array([0, 0, 8])
            for i in range(n + 1): p = a + (b - a) * i / n; self.lines([tuple(p + f), tuple(p + u)], bar)
            for q in ((f, 3), (u, 5)): self.band(a + q[0], b + q[0], q[1], top)
            if posts:
                for p in (a, b): self.band(p, p + u, 4, top)

    def band(self, a, b, w, tone, pen="pen"):
        """A straight bar, w centimetres thick, always seen as wide."""
        (ax, ay), (bx, by) = self.at(*a), self.at(*b); d = np.array([bx - ax, by - ay]); l = np.hypot(*d)
        if l < .5: return
        n = np.array([-d[1], d[0]]) / l * w * self.k; p = [(ax + n[0], ay + n[1]), (bx + n[0], by + n[1]), (bx - n[0], by - n[1]), (ax - n[0], ay - n[1])]; self.fill2(p, tone)
        if pen: self.line2(p[0], p[1], pen); self.line2(p[2], p[3], pen)

    def stairs(self, x0, z1, run, n, y0, y1, way=1):
        """A flight of steel steps from (x0, z1) down along x. way: +1 towards larger x."""
        rise = z1 / n; X = lambda i: x0 + way * run * i
        order = range(n) if way > 0 else range(n - 1, -1, -1)
        for i in order:                                           # the treads, seen from above, and what is open between them
            z = z1 - rise * (i + 1); a, b = sorted((X(i), X(i + 1))); self.box(a, b, y0, y1, z - 5, z, "tread", "iron", "iron_d")
        e = 16; s = [(X(0), y1, z1), (X(n), y1, 0), (X(n), y1, -0.0), (X(n) - way * e, y1, 0), (X(0), y1, z1 - e * rise / run - 8)]
        self.face([(X(0), y1, z1 + 4), (X(n), y1, 8), (X(n), y1, 0), (X(n) - way * 20, y1, 0), (X(0), y1, z1 - 22)], "iron", "pen")
        k = z1 / (run * n); m = 6
        for i in range(m + 1): t = i / m; p = np.array([X(0) + (X(n) - X(0)) * t, y1, z1 * (1 - t)]); self.band(p, p + [0, 0, 84], 2.5, "iron_l")
        for h, w in ((46, 2), (84, 4)): self.band((X(0), y1, z1 + h), (X(n), y1, h), w, "iron_l")

    # ---- green things: clumps of leaves, lit from the upper left
    def leafy(self, clumps, tones, pen, seed, leaf=11.0, light=(-.62, -.02, .46), specks=0.0):
        """clumps: (across, up, radius) in pixels of the sprites around the foot, the ones behind first. Every clump is a heap of small dabs, first the
        dark ones, on top the light ones. Gives a drawing for stamp(). specks: how many single dabs of the lightest tone lie scattered on it."""
        k = self.k; rs = np.random.RandomState(seed); c = np.array(clumps, float) * k; q = leaf * k; m = int(q * 1.6) + 3; x0, x1 = int((c[:, 0] - c[:, 2]).min()) - m, int((c[:, 0] + c[:, 2]).max()) + m; y0, y1 = int((-c[:, 1] - c[:, 2]).min()) - m, int((-c[:, 1] + c[:, 2]).max()) + m; w, h = x1 - x0, y1 - y0
        out = np.zeros((h, w), np.uint16); T = [self.tone(t) for t in tones]; dabs = []; Y, X = np.mgrid[0:h, 0:w]
        for i in range(14):                                       # the dabs: ovals lying in many directions
            a = np.pi * i / 14; r = int(np.ceil(q * 1.15)); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; u, v = xx * np.cos(a) + yy * np.sin(a), yy * np.cos(a) - xx * np.sin(a); dabs.append(((u / max(q, .7)) ** 2 + (v / max(q * .64, .7)) ** 2 <= 1, r))
        def put(x, y, tone):
            d, r = dabs[rs.randint(14)]; X0, Y0 = int(round(x)) - r, int(round(y)) - r; a, b, e, f = max(0, X0), max(0, Y0), min(w, X0 + 2 * r + 1), min(h, Y0 + 2 * r + 1)
            if e > a and f > b: s = out[b:f, a:e]; s[d[b - Y0:f - Y0, a - X0:e - X0]] = tone
        for cx, up, cr in c:
            px, py = cx - x0, -up - y0; out[(X - px) ** 2 + (Y - py) ** 2 <= (cr * .9) ** 2] = T[3]; n = int(5.0 * (cr / q) ** 2) + 12; t = rs.uniform(0, 2 * np.pi, n); d = np.sqrt(rs.uniform(0, 1, n)) * max(.2, 1 - .55 * q / cr); u, v = np.cos(t) * d, np.sin(t) * d; lit = -.52 * u - .84 * v + rs.uniform(-.17, .17, n)
            rim = int(2 * np.pi * cr / (q * 1.05)); [put(px + np.cos(a) * (cr - q * .55), py + np.sin(a) * (cr - q * .55), T[3]) for a in np.arange(rim) * 2 * np.pi / rim]
            for lv, tone in zip(light, (T[2], T[1], T[0])):
                for a, b in zip(u[lit > lv], v[lit > lv]): put(px + a * cr, py + b * cr, tone)
                e = np.arange(rim) * 2 * np.pi / rim; e = e[(-.52 * np.cos(e) - .84 * np.sin(e)) > lv + .12]; [put(px + np.cos(a) * (cr - q * .55), py + np.sin(a) * (cr - q * .55), tone) for a in e]
            for a, b in zip(u, v):
                if rs.rand() < specks: put(px + a * cr, py + b * cr, T[0])
        solid = np.pad(out > 0, 1); edge = solid[1:-1, 1:-1] & ~(solid[:-2, 1:-1] & solid[2:, 1:-1] & solid[1:-1, :-2] & solid[1:-1, 2:]); out[edge] = self.tone(pen); return out, (-x0, -y0)

    def tree(self, x, y, tall, wide, tones=("leaf_a", "leaf_b", "leaf_c", "leaf_d"), pen="leaf_p", seed=1, trunk="bark", crown=None, leaf=12.0, specks=.03, stem=.045):
        """tall and wide in centimetres. The crown is a heap of clumps, broad below and round above."""
        if not self.seen(x, y, tall * 3, wide * 2, wide): return
        k = self.k; H, W = tall * 2.36, wide * 1.93; rs = np.random.RandomState(seed); th = max(5, wide * stem); self.change(self.ring((x + tall * .16, y - tall * .02, 0), wide * .42), "_s")
        fork = H * .42; foot = self.at(x, y); b = lambda u, v: (foot[0] + u * k, foot[1] - v * k)
        self.fill2([b(-th, -2), b(th * .9, -2), b(th * .62, fork), b(-th * .5, fork)], trunk); self.fill2([b(th * .15, -2), b(th * .9, -2), b(th * .62, fork), b(th * .2, fork)], trunk + "_d")
        for p, q in (((-th, -2), (-th * .5, fork)), ((th * .9, -2), (th * .62, fork))): self.line2(b(*p), b(*q), "pen")
        n = crown or 15; R = W * .185; cl = []; top, low = H - R, fork + R * .55
        for v, a, m in ((.98, .16, 2), (.80, .30, 4), (.55, .36, 5), (.28, .35, 5), (.08, .22, 3)):   # rows from above to below, broad in the middle
            for i in range(m): cl.append(((i - (m - 1) / 2) / max(1, (m - 1) / 2) * W * a + rs.uniform(-.03, .03) * W, low + (top - low) * v + rs.uniform(-.035, .035) * H, R * rs.uniform(.9, 1.2)))
        cl.insert(0, (0, (top + low) / 2, R * 1.9)); self.stamp(self.leafy(cl, tones, pen, seed, leaf, specks=specks), x, y)

    def shrub(self, x, y, h, w, tones=("leaf_a", "leaf_b", "leaf_c", "leaf_d"), pen="leaf_p", seed=1, flowers=None, n=4):
        """A low bush."""
        if not self.seen(x, y, h * 3, w * 2, w): return
        rs = np.random.RandomState(seed); H, W = h * 2.36, w * 1.93; self.change(self.ring((x + h * .22, y, 0), w * .5), "_s"); R = min(H * .55, W * .36); cl = [((i / max(1, n - 1) - .5) * (W - 2 * R) + rs.uniform(-.05, .05) * W, H - R + rs.uniform(-.12, .02) * H, R * rs.uniform(.85, 1.1)) for i in range(n)] + [((i / max(1, n - 1) - .5) * (W - 1.6 * R), R * .72, R * rs.uniform(.8, .95)) for i in range(n)]
        a, foot = self.leafy(cl, tones, pen, seed, 9.0, specks=.04)
        if flowers: self.dots(a, foot, cl, flowers, rs, W)
        self.stamp((a, foot), x, y)

    def dots(self, a, foot, cl, tones, rs, W):
        """Blossoms on a bush: round heads in two tones."""
        k = self.k
        for cx, up, r in cl:
            for _ in range(3):
                t = rs.uniform(0, 2 * np.pi); d = rs.uniform(.1, .7) * r; X, Y = int(foot[0] + (cx + np.cos(t) * d) * k), int(foot[1] - (up + np.sin(t) * d * .9) * k); q = max(2, int(rs.uniform(7, 10) * k))
                yy, xx = np.ogrid[-q:q + 1, -q:q + 1]; m = xx * xx + yy * yy <= q * q; l = m & ((xx + q * .35) ** 2 + (yy + q * .35) ** 2 <= (q * .62) ** 2)
                if X - q < 0 or Y - q < 0 or X + q + 1 > a.shape[1] or Y + q + 1 > a.shape[0]: continue
                s = a[Y - q:Y + q + 1, X - q:X + q + 1]; m &= s > 0; l &= s > 0; s[m] = self.tone(tones[1]); s[l] = self.tone(tones[0])

    def cypress(self, x, y, h, w, seed=1, tones=("leaf_a", "leaf_b", "leaf_c", "leaf_d"), pen="leaf_p"):
        """Narrow and pointed."""
        if not self.seen(x, y, h * 3, w * 2, w): return
        H, W = h * 2.36, w * 1.93; self.change(self.ring((x + h * .14, y, 0), w * .55), "_s"); n = 9; cl = [(0, H * (.94 - .86 * i / (n - 1)), W * .5 * (.30 + .70 * np.sin(np.pi * min(1, .12 + .62 * i / (n - 1))))) for i in range(n)]; self.stamp(self.leafy(cl, tones, pen, seed, 7.5), x, y)

    def hedge(self, x0, x1, y0, y1, h, seed=1, tones=("leaf_a", "leaf_b", "leaf_c", "leaf_d"), pen="leaf_p"):
        """A trimmed hedge: a box with leaves on its three sides."""
        self.shade(x0, x1, y0, y1, h); self.box(x0, x1, y0, y1, 0, h, tones[1], tones[2], tones[3], pen, pen); rs = np.random.RandomState(seed); d = self.k
        L = (x1 - x0); D = (y1 - y0)
        def dab(p, tone, q):
            X, Y = self.at(*p); X, Y = int(X), int(Y); q = max(1, int(q * d)); [self.px.__setitem__((slice(max(0, Y + j), max(0, Y + j + 1)), slice(max(0, X - q + abs(j) * 2), max(0, X + q - abs(j) * 2))), self.tone(tone)) for j in range(-(q // 3), q // 3 + 1)]
        for _ in range(int(L * D / 90)): dab((rs.uniform(x0 + 4, x1 - 4), rs.uniform(y0 + 4, y1 - 4), h), tones[0] if rs.rand() < .6 else tones[2], rs.uniform(3, 6))
        for _ in range(int(L * h / 210)): dab((rs.uniform(x0 + 4, x1 - 4), y1, rs.uniform(6, h - 6)), tones[1] if rs.rand() < .5 else tones[3], rs.uniform(3, 6))
        for _ in range(int(D * h / 210)): dab((x1, rs.uniform(y0 + 4, y1 - 4), rs.uniform(6, h - 6)), tones[2], rs.uniform(3, 5))

    # ---- the street
    def fence(self, x0, x1, y, h, tone="plank", gap=14, side="y"):
        """Upright boards with two rails."""
        for z in (h * .3, h * .8): self.on(side, y, x0, x1, z - 4, z + 4, tone + "_d", "pen")
        a = x0
        while a < x1 - 4: self.on(side, y, a, a + gap * .72, 0, h + (3 if int((a - x0) / gap) & 1 else 0), tone if side == "y" else tone + "_d", "pen"); a += gap

    def lamp(self, x, y, h=430, arm=(0, -60)):
        """A street lamp; its light falls on the ground around it at night."""
        self.pool((x + arm[0], y + arm[1], 0), (300, 205, 120)); self.box(x - 9, x + 9, y - 9, y + 9, 0, 26, "iron_l", "iron", "iron_d"); self.band((x, y, 26), (x, y, h), 3.2, "iron"); self.band((x, y, h), (x + arm[0], y + arm[1], h + 14), 2.6, "iron"); e = (x + arm[0], y + arm[1]); self.box(e[0] - 14, e[0] + 14, e[1] - 26, e[1] + 26, h + 8, h + 20, "iron_l", "iron", "iron_d"); self.on_y(e[1] + 26, e[0] - 14, e[0] + 14, h + 2, h + 9, "bulb", "pen"); self.on_x(e[0] + 14, e[1] - 26, e[1] + 26, h + 2, h + 9, "bulb", "pen")

    def pole(self, x, y, h=820):
        """A concrete pole with its cross arms and a transformer."""
        self.shade(x - 10, x + 10, y - 10, y + 10, 60); (ax, ay), (bx, by) = self.at(x, y, 0), self.at(x, y, h); w = 15 * self.k; self.fill2([(ax - w, ay), (bx - w * .7, by), (bx + w * .7, by), (ax + w, ay)], "stone_l"); self.fill2([(ax + w * .2, ay), (bx + w * .15, by), (bx + w * .7, by), (ax + w, ay)], "stone_d"); self.line2((ax - w, ay), (bx - w * .7, by), "pen"); self.line2((ax + w, ay), (bx + w * .7, by), "pen"); self.line2((bx - w * .7, by), (bx + w * .7, by), "pen")
        for z in (h - 40, h - 95): self.box(x - 70, x + 70, y - 5, y + 5, z, z + 9, "iron_l", "iron", "iron_d"); [self.box(x + q - 4, x + q + 4, y - 4, y + 4, z + 9, z + 22, "white", "white_l", "white_d") for q in (-60, -20, 25, 60)]
        c = self.at(x + 14, y + 26, h - 220); r = 24 * self.k; self.fill2([(c[0] - r, c[1]), (c[0] + r, c[1]), (c[0] + r, c[1] - 78 * 2.0 * self.k), (c[0] - r, c[1] - 78 * 2.0 * self.k)], "steel_l"); self.fill2([(c[0] + r * .3, c[1]), (c[0] + r, c[1]), (c[0] + r, c[1] - 156 * self.k), (c[0] + r * .3, c[1] - 156 * self.k)], "steel_d"); p = [(c[0] - r, c[1]), (c[0] + r, c[1]), (c[0] + r, c[1] - 156 * self.k), (c[0] - r, c[1] - 156 * self.k)]
        for a, b in zip(p, p[1:] + p[:1]): self.line2(a, b, "pen")

    def wire(self, a, b, sag=40, tone="wire"):
        a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 26); p = [tuple(a + (b - a) * s - [0, 0, sag * 4 * s * (1 - s)]) for s in t]; self.lines(p, tone)

    def van(self, x, y, long=330, wide=145, paint="van", way="x"):
        """A small box-shaped van, its nose towards larger x (or y)."""
        self.change([(x + 8, y, 0), (x + long + 60, y, 0), (x + long + 60, y + wide, 0), (x + 8, y + wide, 0)] if way == "x" else [(x, y + 8, 0), (x + wide + 60, y + 8, 0), (x + wide + 60, y + long, 0), (x, y + long, 0)], "_s")
        # outline of its side: along, upwards
        o = [(0, 34), (0, 150), (14, 176), (235, 178), (296, 108), (328, 100), (332, 40)]; s = long / 332; P = [(a * s, z) for a, z in o]; put = (lambda a, b, z: (x + a, y + b, z)) if way == "x" else (lambda a, b, z: (x + b, y + a, z)); L, D = (paint + "_l", paint + "_d") if way == "x" else (paint + "_d", paint + "_l")
        for (a, z), (c, w), tone in zip(P[1:], P[2:], (paint, paint, "glass", paint, D)): self.face([put(a, 0, z), put(c, 0, w), put(c, wide, w), put(a, wide, z)], tone, "pen")
        side = wide; self.face([put(a, side, z) for a, z in P], L, "pen"); W = lambda a0, a1, z0, z1, b0=0, b1=0: self.face([put(a0 * s, side, z1), put((a1 - b1) * s, side, z1), put(a1 * s, side, z0), put(a0 * s, side, z0)], "glass", "pen")
        W(16, 110, 112, 162); W(120, 196, 112, 162); W(204, 284, 112, 162, 0, 46); self.lines([put(115 * s, side, 40), put(115 * s, side, 168)], "pen"); self.lines([put(200 * s, side, 40), put(200 * s, side, 168)], "pen"); self.lines([put(4, side, 96), put(326 * s, side, 96)], paint + "_d")
        for a in (58, 272):
            c = put(a * s, side, 33); r = lambda q: [(c[0] + (p[0] - c[0]), p[1], p[2]) for p in self.ring(c, q, "y" if way == "x" else "x")]; self.face(r(33), "tyre", "pen"); self.face(r(17), "steel_l", "pen"); self.face(r(6), "steel_d")
        f = 332 * s; [self.face([put(f, b0, 88), put(f, b1, 88), put(f, b1, 68), put(f, b0, 68)], "lamp", "pen") for b0, b1 in ((10, 38), (wide - 38, wide - 10))]; self.face([put(f, 44, 82), put(f, wide - 44, 82), put(f, wide - 44, 62), put(f, 44, 62)], "steel_d", "pen"); self.face([put(f, 4, 48), put(f, wide - 4, 48), put(f, wide - 4, 36), put(f, 4, 36)], "steel_d", "pen")

    def bicycle(self, x, y, paint="red", way="x"):
        """A town bicycle: a low frame, mudguards, a basket in front and a carrier behind. Everything is as thick as it really is, so that it doesn't turn into scratches."""
        put = (lambda a, z: (x + a, y, z)) if way == "x" else (lambda a, z: (x, y + a, z)); pl = "y" if way == "x" else "x"
        def hoop(c, r, w, tone, a0=0.0, a1=2 * np.pi):
            q = np.linspace(a0, a1, 33); at = (lambda r: [put(c[0] + np.cos(v) * r, c[1] + np.sin(v) * r) for v in q]); self.face(at(r) + at(r - w)[::-1], tone)
        self.band(put(104, 34), put(116, 60), 1.2, "steel_l", None); self.band(put(96, 62), put(132, 62), 2.4, "steel_l", None); self.band(put(-1, 34), put(-14, 62), 0.1, "steel_l", None)
        for a in (0, 104):
            hoop((a, 33), 33, 4.6, "tyre"); hoop((a, 33), 28.4, 1.5, "steel_l"); [self.lines([put(a, 33), p], "steel_l") for p in self.ring(put(a, 33), 27, pl, n=10)]; hoop((a, 33), 37.5, 2.4, paint, .25, 2.7); self.face(self.ring(put(a, 33), 3.4, pl, n=12), "tyre")
        for p, q, w in (((104, 33), (62, 28), 2.6), ((104, 33), (78, 66), 2.2), ((62, 28), (80, 74), 3.4), ((62, 28), (22, 58), 4.0), ((66, 40), (20, 68), 3.4), ((0, 33), (18, 62), 3.2), ((18, 60), (24, 86), 3.4)): self.band(put(*p), put(*q), w, paint, None)
        self.face(self.ring(put(62, 28), 7.5, pl, n=16), "steel_l"); self.face(self.ring(put(62, 28), 3.5, pl, n=12), "tyre"); self.band(put(62, 28), put(55, 14), 2, "tyre", None); self.band(put(50, 14), put(60, 14), 3, "tyre", None)
        self.band(put(80, 74), put(82, 84), 2.2, "steel_l", None); self.face([put(70, 84), put(98, 83), put(97, 90), put(86, 90)], "tyre"); self.band(put(24, 86), put(42, 95), 2.4, "steel_l", None); self.band(put(34, 91), put(48, 98), 4, "tyre", None)
        self.face([put(-20, 66), put(12, 66), put(17, 92), put(-25, 92)], "steel_l"); [self.lines([put(-20 + 32 * t, 66), put(-25 + 42 * t, 92)], "tyre") for t in (0, .2, .4, .6, .8, 1)]; [self.lines([put(-20 - 5 * t, 66 + 26 * t), put(12 + 5 * t, 66 + 26 * t)], "tyre") for t in (0, .33, .66, 1)]

