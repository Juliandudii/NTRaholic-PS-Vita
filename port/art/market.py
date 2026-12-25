"""The old quarter around the night market.

Centimetres; x = y = 0 is the upper corner of the market's own ground (hidden behind its houses), x runs along the street (down to the right,
to the gate), y across it (down to the left), z = 0 the pavement. The market's ground is LONG x WIDE and shows a dark edge of 31 cm at its two
front sides: at the gate a road passes at the foot of that edge, along the other side it goes on as the wall of a canal, and the lanterns of the
stalls mirror themselves in the water. Behind the market and at its far end stand the other houses of the quarter.

Two looks: the evening, when the market is open, and the hours after midnight. The game draws everything that stands on the market's ground in
front of this picture, so nothing beyond the two front edges may be higher than high() says."""
import numpy as np
from land import Tones, rgb
from yard import Place

LONG, WIDE = 1878, 1299.5; LOW = -31.4; WATER = -165.0; BANK = 1960
AT = (-18.72, 26.51, .01)                                         # where x = y = z = 0 lies in the scene (y upwards), and how large a pixel of the sprites is there


def high(x, y):
    """How high something at this place may be without reaching into the market's ground."""
    return max(.818 * (x - LONG), .818 * (y - WIDE)) + LOW


class Night(Tones):
    """Materials at night. Every one can be further away (haze) and lie in the light or the shade of something; those relatives are made when they are needed."""
    FOG = (np.array((33, 38, 66.)), np.array((26, 31, 56.)))
    # what light does: how much brighter the material gets, what is added, how much of it is left after midnight
    LIGHT = {"s1": (.82, (0, 0, 0), 1), "s2": (.66, (0, 0, 2), 1), "c1": (1.05, (0, 2, 4), 1), "c2": (1.11, (1, 5, 8), 1), "c3": (1.20, (3, 9, 13), 1), "w1": (1.06, (6, 5, 0), .12), "w2": (1.15, (15, 12, 1), .12), "w3": (1.28, (30, 24, 4), .12),
             "l1": (1.05, (8, 4, 0), .8), "l2": (1.13, (19, 10, 0), .8), "p1": (1.02, (7, 1, 7), 1), "p2": (1.05, (14, 2, 14), 1)}
    OWN = ("lit", "lamp", "neon", "mir")                          # these shine themselves

    def __init__(self):
        super().__init__(); self.kind = []

    def add(self, name, eve, mid=None):
        e = np.array(rgb(eve) if isinstance(eve, str) else eve, float); m = np.array(rgb(mid) if isinstance(mid, str) else mid, float) if mid is not None else e * .95; return self._put(name, (e, m), (name, 0, ()))

    def _put(self, full, row, kind):
        self.names[full] = len(self.table); self.table.append([np.clip(v, 0, 255) for v in (row[0], row[1], row[1], row[1])]); self.kind.append(kind); return self.names[full]

    def mixed(self, base, haze=0, light=()):
        light = tuple(sorted(light)); full = base + ("|" + ",".join(light) if light else "") + (f"@{haze}" if haze else "")
        if full not in self.names:
            row = [np.array(v) for v in self.table[self.names[base]][:2]]; own = base.startswith(self.OWN)
            for n in light:
                k, more, late = self.LIGHT[n]; row = [c * (1 + (k - 1) * q) + np.array(more, float) * q for c, q in zip(row, (1, late))]
            row = [c + (h - c) * haze / 100 * (.55 if own else 1) for c, h in zip(row, self.FOG)]; self._put(full, row, (base, haze, light))
        return self.names[full]

    def family(self, name, day, **_):
        return self.add(name, day)


def tones():
    t = Night(); A = t.add; A("none", "000000"); A("pen", "1f1f2f"); A("pen_f", "2b2c40"); A("wire", "1b1c2c")
    # the ground: the market's own paints
    for n, c in (("pave", "41454b"), ("pave_j", "3a3d43"), ("pave_l", "444850"), ("kerb", "575a5f"), ("kerb_j", "4d5056"), ("kerb_d", "2c2e31"), ("brick", "694d50"), ("brick2", "5c3f42"), ("brick_j", "4a373a"), ("edge", "25262a"), ("edge_l", "191b20"), ("walk", "3b3e46"), ("walk_j", "33363e"), ("walk_l", "41444d"), ("road", "2d3038"), ("road_l", "31343d"), ("road_d", "282b33"), ("line", "7f838d"), ("line_d", "6a6e79"), ("back", "33363f"), ("back_l", "383c45"), ("back_d", "2c2f38"), ("soil", "2f2b30"), ("grass", "2f4138"), ("grass_l", "385045"), ("grass_d", "27362f"), ("stone", "40434f"), ("stone_l", "4d515e"), ("stone_d", "32343f"), ("stone_j", "2b2d38"), ("moss", "34403b")): A(n, c)
    for n, c in (("water", "1c2743"), ("water_l", "26355a"), ("water_m", "2f4470"), ("water_d", "151d34"), ("water_e", "111729")): A(n, c)
    A("mir_a", "f0c469", "cfa65c"); A("mir_b", "c98440", "a96f3a"); A("mir_c", "7c5440", "684a3f"); A("mir_w", "d9c77e", "33405c"); A("mir_v", "8d7f58", "27324f"); A("mir_k", "4d8fb0", "44809f"); A("mir_n", "315a7c", "2d5272")
    # houses: the side that looks down to the left, the one that looks down to the right (_d), a little darker for bands (_b)
    for n, l, d in (("grey", "888f9a", "626680"), ("mauve", "8a829d", "646383"), ("slate", "737d92", "555a75"), ("sand", "918a8b", "68647a"), ("sage", "7c8a8b", "586273"), ("rose", "9a8490", "6f6178"), ("wood", "5a4848", "42363f"), ("dark", "565b6d", "414457")):
        A(n, l); A(n + "_d", d); A(n + "_b", [v * .84 for v in rgb(l)]); A(n + "_db", [v * .80 for v in rgb(d)])
    for n, c in (("board", "4f4147"), ("board_d", "3a323d"), ("board_j", "372e37"), ("base", "484d5e"), ("base_j", "3a3f4e"), ("base_d", "35364a"), ("base_dj", "2a2b3d"), ("band", "444549"), ("band_d", "312f3a"), ("shut", "6f7486"), ("shut_j", "5b6073"), ("shut_d", "50546b"), ("shut_dj", "43475d")): A(n, c)
    # roofs: the slope towards us, the ones that look away (_b), their seams
    for n, c, b in (("roof", "23263e", "191833"), ("roof2", "2b3145", "20233a"), ("roof3", "33303f", "252334"), ("tin", "363a59", "2a2c49")):
        c, b = np.array(rgb(c), float), np.array(rgb(b), float); A(n, c); A(n + "_b", b); A(n + "_s", c * .70); A(n + "_h", c * .86); A(n + "_bs", b * .82); A(n + "_c", c * 1.18)
    for n, c in (("flat", "2d333e"), ("flat_l", "343b47"), ("flat_d", "262b36"), ("fascia", "444549"), ("fascia_d", "312f3a"), ("gutter", "2e2e40"), ("gutter_d", "1e1e2b")): A(n, c)
    # windows: lit the whole night (_n), lit in the evening, dark
    A("lit", "efeba7", "7a8794"); A("lit_d", "c3bd74", "4e5871"); A("lit_n", "efe3a0"); A("lit_nd", "c6b96f"); A("lit_o", "c98f52", "565672"); A("lit_c", "e2c48a", "6d7889"); A("lit_cd", "b79a5c", "4a5069"); A("lit_b", "a9c3cf", "5d6f84"); A("lit_bd", "7f9aae", "465069")
    A("glass", "5c6c80", "566578"); A("glass_l", "6d7f92", "65768a"); A("glass_d", "424a64", "3e465f"); A("glass_dl", "4e5872", "49536c"); A("frame", "3b3b46"); A("frame_w", "63453e"); A("frame_d", "433130"); A("paper", "8a8f96", "7a8290")
    for n, c in (("iron_l", "4c4e5f"), ("iron", "33343f"), ("iron_d", "26262f"), ("steel_l", "8f95a3"), ("steel_d", "334c5d"), ("white", "66687e"), ("white_l", "7d7f90"), ("white_d", "51536c"), ("white_g", "3a4a5c"), ("tyre", "1c1c26"), ("rust", "7a4b41"), ("gold", "9d8149"), ("gold_d", "6d5638"), ("wood_l", "63453e"), ("wood_m", "4a3633"), ("wood_n", "3f2d2b"), ("wood_e", "2b2022"), ("red", "ad3333"), ("red_d", "751f1f"), ("blue", "2f3c74"), ("blue_d", "1a1f45"), ("blue_l", "4a5c9a"), ("cream", "c4bfae"), ("trim", "7f8593"), ("trim_l", "6c7180"), ("trim_d", "4e5263")): A(n, c)
    for n, c in (("van", "8d93a4"), ("car", "5f7597")): A(n, c); A(n + "_l", [v * .86 for v in rgb(c)]); A(n + "_d", [v * .62 for v in rgb(c)])
    A("lamp", "9be6f5"); A("lamp_m", "5fcde4"); A("lamp_d", "447ebf"); A("lamp_h", "f4ecc4", "b9b694")
    A("neon_p", "e274bd", "7a5a80"); A("neon_c", "6fcbdc", "4f6f86"); A("neon_y", "ecd06a", "857a5a"); A("neon_g", "8fd08c", "59776a"); A("neon_r", "d95a52", "7c4650"); A("lamp_a", "fffbe8"); A("lamp_b", "f8de7f"); A("lamp_o", "f6b552"); A("lamp_r", "de7741")
    # green things at night: the tones of the plants, dark and blue
    for n, cs in (("leaf", ("4a6a52", "39553f", "2b4336", "20332d", "18262a")), ("willow", ("5b7a58", "456345", "334d3b", "263b32", "1b2a2c")), ("pink", ("b98aa2", "916785", "6b4b69", "4d3852", "35293f")), ("pine", ("3b5a4e", "2d483f", "223832", "1a2b29", "142123"))):
        for k, c in zip("abcdp", cs): A(f"{n}_{k}", c)
    A("bark", "4d3d3f"); A("bark_d", "382d34"); return t


class Quarter(Place):
    def tone(self, name):
        return self.t.mixed(name, round(self.haze * 100)) if self.haze else self.t[name]

    def change(self, pts, to, flat=False):
        """Light or shade ("_s": shade) on what is already painted there. The stronger one of two of the same kind counts."""
        r = self.mask(pts if flat else [self.at(*q) for q in pts])
        if r is None:
            return
        to = {"_s": "s1", "_1": "c1", "_2": "c2", "_3": "c3"}.get(to, to); a = self.px[r[0]]; v = a[r[1]]; u, back = np.unique(v, return_inverse=True); o = u.copy()
        for i, n in enumerate(u):
            base, haze, light = self.t.kind[n]
            if base.startswith(self.t.OWN): continue
            old = [x for x in light if x[0] == to[0]]
            if old and old[0] >= to: continue
            o[i] = self.t.mixed(base, haze, [x for x in light if x[0] != to[0]] + [to])
        a[r[1]] = o[back.reshape(-1)]

    def shade(self, x0, x1, y0, y1, h, run=0):
        """At night a thing only darkens the ground close to it."""
        d = min(26, 8 + h * .05); self.change([(x0 - 4, y1, 0), (x0 - 4, y1 + d * .8, 0), (x1 + d * .5, y1 + d * .8, 0), (x1 + d, y1 + d * .3, 0), (x1 + d, y0 - 4, 0), (x1, y0 - 4, 0), (x1, y1, 0)], "s2")

    def glow(self, c, sizes, kind, plane="z", squash=1.0):
        """Light on a plane in steps with hard edges, the weakest first."""
        for i, r in enumerate(sizes):
            if r: self.change(self.ring(c, r, plane, squash), f"{kind}{i + 1}")

    # ---- roofs with standing seams, like those of the market
    def seams(self, eave, ridge, tone, back=False, gap=42):
        (a, b), (c, d) = [np.array(e, float) for e in (eave, ridge)]; f = tone + ("_b" if back else ""); s = tone + ("_bs" if back else "_s"); self.face([tuple(a), tuple(b), tuple(d), tuple(c)], f); L = np.linalg.norm(b - a); n = max(2, round(L / gap)); at = lambda t, u: tuple(a + (b - a) * t + (c + (d - c) * t - a - (b - a) * t) * u)
        for i in range(1, n):
            t = i / n; w = 4.5 / L; self.face([at(t - w, 0), at(t + w, 0), at(t + w, 1), at(t - w, 1)], s)
            if not back: self.lines([at(t + .30 / n, 0), at(t + .30 / n, 1)], tone + "_h")
        self.lines([tuple(a), tuple(b), tuple(d), tuple(c), tuple(a)], "pen")

    def gable(self, x0, x1, y0, y1, z, up, roof, wall, along="y", over=30, end=22):
        """A roof with two slopes on a house. along: how its ridge runs."""
        T = (lambda a, b, c: (a, b, c)) if along == "x" else (lambda a, b, c: (b, a, c)); a0, a1, b0, b1 = (x0, x1, y0, y1) if along == "x" else (y0, y1, x0, x1); m = (b0 + b1) / 2; drop = up * over / ((b1 - b0) / 2); th = 8; A0, A1 = a0 - end, a1 + end; hi, lo = z + up + th, z - drop + th
        self.face([T(a1, b0, z), T(a1, m, z + up), T(a1, b1, z)], wall + ("_d" if along == "x" else "")); self.lines([T(a1, b1, z), T(a1, b0, z)], wall + ("_d" if along == "x" else ""))
        self.seams((T(A0, b0 - over, lo), T(A1, b0 - over, lo)), (T(A0, m, hi), T(A1, m, hi)), roof, True); self.seams((T(A0, b1 + over, lo), T(A1, b1 + over, lo)), (T(A0, m, hi), T(A1, m, hi)), roof)
        self.face([T(A0, b1 + over, lo), T(A1, b1 + over, lo), T(A1, b1 + over, lo - th), T(A0, b1 + over, lo - th)], "fascia" if along == "x" else "fascia_d", "pen")
        for p, q in (((b1 + over, lo), (m, hi)), ((m, hi), (b0 - over, lo))): self.face([T(A1, p[0], p[1]), T(A1, q[0], q[1]), T(A1, q[0], q[1] - th), T(A1, p[0], p[1] - th)], "fascia_d" if along == "x" else "fascia", "pen")
        self.cap(T(A0, m, hi), T(A1, m, hi), roof, .8)

    def awning(self, side, at, a0, a1, z, out=62, drop=34, roof="tin"):
        """A little roof along a wall."""
        P = (lambda a, o, z: (a, at + o, z)) if side == "y" else (lambda a, o, z: (at + o, a, z))
        self.seams((P(a0, out, z - drop), P(a1, out, z - drop)), (P(a0, 0, z), P(a1, 0, z)), roof, False, 36); self.face([P(a0, out, z - drop), P(a1, out, z - drop), P(a1, out, z - drop - 5), P(a0, out, z - drop - 5)], "gutter" if side == "y" else "gutter_d", "pen")
        if side == "y": self.face([P(a1, out, z - drop), P(a1, 0, z), P(a1, 0, z - drop)], "trim_d", "pen")
        else: self.face([P(a1, out, z - drop), P(a1, 0, z), P(a1, 0, z - drop)], "trim_l", "pen")

    # ---- walls and what is in them
    def walls(self, x0, x1, y0, y1, h, wall, z=0.0, base=None, band=None):
        self.shade(x0, x1, y0, y1, h) if z == 0 else None; self.on_y(y1, x0, x1, z, h, wall, "pen"); self.on_x(x1, y0, y1, z, h, wall + "_d", "pen")
        if base: self.blocks("y", y1, x0, x1, z, z + base); self.blocks("x", x1, y0, y1, z, z + base)
        for b in band or (): self.on_y(y1, x0, x1, b, b + 9, "band"); self.on_x(x1, y0, y1, b, b + 9, "band_d")

    def blocks(self, side, at, a0, a1, z0, z1, high_=17, long_=54, t="base", shift=0):
        """Courses of stone."""
        d = "" if side == "y" else "_d"; j = t + ("_j" if side == "y" else "_dj") if t == "base" else t + "_j"; self.on(side, at, a0, a1, z0, z1, t + d if t == "base" else t, "pen"); P = (lambda a, z: (a, at, z)) if side == "y" else (lambda a, z: (at, a, z)); n = max(1, round((z1 - z0) / high_)); s = (z1 - z0) / n
        for i in range(n):
            if i: self.lines([P(a0, z0 + i * s), P(a1, z0 + i * s)], j)
            a = a0 + long_ * (.35 + .5 * (i & 1)) + (i * 7 + shift) % 11
            while a < a1 - 6: self.lines([P(a, z0 + i * s), P(a, z0 + (i + 1) * s)], j); a += long_

    def pane(self, side, at, a0, a1, z0, z1, panes=2, on=1, frame="frame", curtain=0):
        """A window of today. on: 0 dark, 1 lit in the evening, 2 lit the whole night, 3 a curtain with light behind it, 4 the blue light of a television."""
        d = side == "x"; self.on(side, at, a0, a1, z0, z1, frame, "pen"); f = 4; w = (a1 - a0 - f) / panes; g = (("glass_d" if d else "glass"), ("lit_d" if d else "lit"), ("lit_nd" if d else "lit_n"), ("lit_cd" if d else "lit_c"), ("lit_bd" if d else "lit_b"))[on]
        for i in range(panes):
            p, q = a0 + f + i * w, a0 + (i + 1) * w; self.on(side, at, p, q, z0 + f, z1 - f, g)
            if on == 0: self.on(side, at, p, q, z0 + (z1 - z0) * .55, z1 - f, "glass_dl" if d else "glass_l")
            if curtain and on in (1, 2): c = (q - p) * .3; self.on(side, at, *((p, p + c) if i == 0 else (q - c, q)), z0 + f, z1 - f, "lit_cd" if d else "lit_c")

    def lattice(self, side, at, a0, a1, z0, z1, n=6, m=3, on=1, leaves=2):
        """A paper window with thin wooden bars."""
        d = side == "x"; self.on(side, at, a0, a1, z0, z1, "frame_w" if not d else "frame_d", "pen"); f = 4; g = {0: "glass_d" if d else "paper", 1: "lit_o" if d else "lit", 2: "lit_nd" if d else "lit_n"}[on]; w = (a1 - a0 - f) / leaves; P = (lambda a, z: (a, at, z)) if side == "y" else (lambda a, z: (at, a, z))
        for i in range(leaves):
            p, q = a0 + f + i * w, a0 + (i + 1) * w; self.on(side, at, p, q, z0 + f, z1 - f, g); k = max(2, n // leaves)
            for j in range(1, k): a = p + (q - p) * j / k; self.lines([P(a, z0 + f), P(a, z1 - f)], "frame_w"); self.lines([P(a + .8, z0 + f), P(a + .8, z1 - f)], "frame_w")
            for j in range(1, m): z = z0 + f + (z1 - z0 - 2 * f) * j / m; self.lines([P(p, z), P(q, z)], "frame_w"); self.lines([P(p, z + .7), P(q, z + .7)], "frame_w")

    def entrance(self, side, at, a0, a1, h, on=1, kind="paper", z=0.0):
        """A door: sliding with paper or glass, or a closed wooden one."""
        self.on(side, at, a0 - 5, a1 + 5, z, z + h + 5, "frame_w" if side == "y" else "frame_d", "pen")
        if kind == "paper": self.lattice(side, at, a0, a1, z + 2, z + h, 8, 5, on)
        elif kind == "glass": self.pane(side, at, a0, a1, z + 2, z + h, 2, on)
        else: self.on(side, at, a0, a1, z + 2, z + h, "wood_m" if side == "y" else "wood_n", "pen"); [self.on(side, at, a0 + (a1 - a0) * q, a0 + (a1 - a0) * q + 1.5, z + 2, z + h, "wood_e") for q in (.25, .5, .75)]; self.on(side, at, a1 - 12, a1 - 8, z + h * .42, z + h * .56, "steel_l")

    def shutter(self, side, at, a0, a1, h, z=0.0):
        d = "" if side == "y" else "_d"; j = "shut_j" if side == "y" else "shut_dj"; self.on(side, at, a0 - 4, a1 + 4, z, z + h + 14, "band" if side == "y" else "band_d", "pen"); self.on(side, at, a0, a1, z, z + h, "shut" + d, "pen"); P = (lambda a, z: (a, at, z)) if side == "y" else (lambda a, z: (at, a, z)); [self.lines([P(a0, z + q), P(a1, z + q)], j) for q in np.arange(9, h, 9)]

    def cloth(self, at, a0, a1, z0, z1, tone="blue", mark="blue_l", parts=4):
        """The short curtain over a shop's door, on a wall that looks down to the left."""
        w = (a1 - a0) / parts
        for i in range(parts): p, q = a0 + i * w + .6, a0 + (i + 1) * w - .6; self.face([(p, at, z1), (q, at, z1), (q, at, z0 + (3 if i & 1 else 0)), (p, at, z0 + (0 if i & 1 else 4))], tone, "pen"); self.face(self.ring(((p + q) / 2, at, (z0 + z1) / 2 + 2), w * .24, "y"), mark)

    def sign(self, side, at, a0, a1, z0, z1, tone, mark, out=8, seed=1, body="frame"):
        """A board with a few strokes that look like writing."""
        rs = np.random.RandomState(seed); P = (lambda a, z: (a, at + out, z)) if side == "y" else (lambda a, z: (at + out, a, z))
        if side == "y": self.box(a0, a1, at, at + out, z0, z1, "iron_l", body, "iron_d")
        else: self.box(at, at + out, a0, a1, z0, z1, "iron_l", "iron_d", body)
        self.on(side, at + out, a0 + 3, a1 - 3, z0 + 3, z1 - 3, tone); w, h = a1 - a0, z1 - z0; n = max(2, round(max(w, h) / min(w, h) * .9))
        for i in range(n):
            c = (a0 + w * (i + .5) / n, (z0 + z1) / 2) if w > h else ((a0 + a1) / 2, z1 - h * (i + .5) / n); r = min(w / (n if w > h else 1), h / (1 if w > h else n)) * .33
            for _ in range(rs.randint(3, 5)):
                if rs.rand() < .55: q = rs.uniform(-.9, .9) * r; self.on(side, at + out, c[0] - r * rs.uniform(.6, 1), c[0] + r * rs.uniform(.6, 1), c[1] + q - 1.1, c[1] + q + 1.1, mark)
                else: q = rs.uniform(-.8, .8) * r; self.on(side, at + out, c[0] + q - 1.2, c[0] + q + 1.2, c[1] - r * rs.uniform(.5, 1), c[1] + r * rs.uniform(.5, 1), mark)

    def cooler(self, x, y, z=0.0, side="y"):
        w, d, h = 74, 28, 56
        if side == "y":
            self.box(x, x + w, y, y + d, z + 5, z + h, "white", "white_l", "white_d"); self.on_y(y + d, x + 8, x + 48, z + 12, z + 50, "white_g", "pen"); [self.lines([(x + 9, y + d, z + q), (x + 47, y + d, z + q)], "white_d") for q in range(16, 50, 5)]; self.on_x(x + w, y + 6, y + d - 6, z + 14, z + 46, "white_g")
        else:
            self.box(x, x + d, y, y + w, z + 5, z + h, "white", "white_l", "white_d"); self.on_x(x + d, y + 26, y + 66, z + 12, z + 50, "white_g", "pen"); [self.lines([(x + d, y + 27, z + q), (x + d, y + 65, z + q)], "white_d") for q in range(16, 50, 5)]; self.on_y(y + w, x + 6, x + d - 6, z + 14, z + 46, "white_g")

    # ---- whole houses
    def house(self, x0, x1, y0, y1, h, wall, roof="roof", kind="y", up=None, seed=1, base=None, late=.12, warm=.62, old=True, front=True):
        """An old house of two low storeys with its windows; kind: the ridge runs along y or x."""
        rs = np.random.RandomState(seed); up = up or (.45 * ((x1 - x0) if kind == "y" else (y1 - y0)) / 2); self.walls(x0, x1, y0, y1, h, wall, base=base, band=[h * .52]); glow = lambda: 2 if rs.rand() < late else 1 if rs.rand() < warm else 0
        if front:
            n = max(1, int((x1 - x0) / 170))
            for i in range(n):
                c = x0 + (x1 - x0) * (i + .5) / n; a = rs.uniform(40, 58)
                if old: self.lattice("y", y1, c - a, c + a, h * .62, h * .62 + 78, 8, 3, glow())
                else: self.pane("y", y1, c - a, c + a, h * .62, h * .62 + 82, 2, glow(), curtain=rs.rand() < .5)
        m = max(1, int((y1 - y0) / 190))
        for i in range(m):
            c = y0 + (y1 - y0) * (i + .5) / m; a = rs.uniform(32, 46)
            for z in (max(76, h * .16 + (base or 0) * .3), h * .64):
                if rs.rand() < .85: (self.lattice("x", x1, c - a, c + a, z, z + 72, 6, 3, glow()) if old else self.pane("x", x1, c - a, c + a, z, z + 76, 2, glow(), curtain=rs.rand() < .5))
        if not base:                                                                      # dark boards at the foot of the walls
            self.on_y(y1, x0, x1, 0, 62, "board", "pen"); self.on_x(x1, y0, y1, 0, 62, "board_d", "pen"); [self.lines([(a, y1, 0), (a, y1, 62)], "board_j") for a in np.arange(x0 + 24, x1 - 6, 24)]; [self.lines([(x1, a, 0), (x1, a, 62)], "base_dj") for a in np.arange(y0 + 24, y1 - 6, 24)]
        a = y0 + 60; q = rs.randint(4)
        if q == 0: self.box(x1, x1 + 26, a - 34, a + 34, h * .40, h * .40 + 46, "white", "white_l", "white_d"); self.on_x(x1 + 26, a - 10, a + 28, h * .40 + 6, h * .40 + 40, "white_g", "pen"); self.lines([(x1, a - 24, h * .40), (x1, a - 24, 66)], "trim_l")
        if q == 1: self.box(x1, x1 + 9, a - 14, a + 12, 96, 128, "trim", "trim", "trim_d"); self.on_x(x1 + 9, a - 7, a + 5, 108, 121, "glass_dl", "pen"); self.lines([(x1, a, 128), (x1, a, h - 8)], "gutter_d")
        if front and q != 1: a = x0 + (x1 - x0) * rs.uniform(.12, .2); self.on_y(y1, a - 12, a + 12, h * .56 + 24, h * .56 + 44, "trim_d", "pen"); [self.lines([(a - 11, y1, h * .56 + z), (a + 11, y1, h * .56 + z)], "band_d") for z in (29, 34, 39)]
        self.on_x(x1, y1 - 12, y1 - 4, 0, h - 6, "gutter_d", "pen"); self.gable(x0, x1, y0, y1, h, up, roof, wall, kind)

    def block(self, x0, x1, y0, y1, h, wall, seed=1, storeys=3, late=.15, warm=.55, rail=False, base=0):
        """A building of today with a flat roof."""
        rs = np.random.RandomState(seed); self.walls(x0, x1, y0, y1, h, wall); s = (h - base) / storeys
        for i in range(storeys):
            z = base + i * s; glow = lambda: 2 if rs.rand() < late else rs.choice([1, 1, 3, 4]) if rs.rand() < warm else 0; n = max(1, int((x1 - x0) / 150)); m = max(1, int((y1 - y0) / 170))
            for j in range(n):
                if (i or base) or rs.rand() < .6: c = x0 + (x1 - x0) * (j + .5) / n; a = 46; self.pane("y", y1, c - a, c + a, z + s * .30, z + s * .78, 2, glow(), curtain=rs.rand() < .5)
            for j in range(m):
                if rs.rand() < .8: c = y0 + (y1 - y0) * (j + .5) / m; a = 38; self.pane("x", x1, c - a, c + a, z + s * .30, z + s * .78, 2, glow(), curtain=rs.rand() < .5)
            if i: self.lines([(x0, y1, z), (x1, y1, z), (x1, y0, z)], wall + "_b")
        # the roof with its low wall around it
        p = 26; self.on_z(h, x0, x1, y0, y1, "flat"); self.on_y(y0, x0, x1, h, h + p, wall + "_b", "pen"); self.on_x(x0, y0, y1, h, h + p, wall + "_db", "pen"); self.sown([(x0 + 20, y0 + 20), (x1 - 20, y1 - 30)], "flat_l", int((x1 - x0) * (y1 - y0) / 5200), seed + 3, (14, 4), h, only=("flat",)); self.sown([(x0 + 20, y0 + 20), (x1 - 20, y1 - 30)], "flat_d", int((x1 - x0) * (y1 - y0) / 7000), seed + 4, (11, 3), h, only=("flat",))
        k = rs.randint(3); cx, cy = x0 + (x1 - x0) * .3, y0 + (y1 - y0) * .32
        if k == 0: self.box(cx - 60, cx + 60, cy - 55, cy + 50, h, h + 96, "flat_l", wall, wall + "_d"); self.entrance("y", cy + 50, cx - 20, cx + 18, 74, 0, "wood", h)
        elif k == 1: self.tank(cx, cy, h)
        else: self.cooler(cx - 60, cy, h); self.cooler(cx + 40, cy, h)
        self.cooler(x1 - 60, y0 + 40, h, "x")
        self.on_y(y1, x0, x1, h, h + p, wall, None); self.on_x(x1, y0, y1, h, h + p, wall + "_d", None); self.lines([(x0, y1, h + p), (x1, y1, h + p), (x1, y0, h + p), (x0, y0, h + p), (x0, y1, h + p), (x0, y1, 0)], "pen"); self.lines([(x1, y1, h + p), (x1, y1, 0)], "pen"); self.lines([(x1, y0, h + p), (x1, y0, 0)], "pen")
        if rail: self.rail([(x0, y0 + 2, h + p), (x0, y1, h + p), (x1, y1, h + p), (x1, y0, h + p)], 60, 22, "trim_l", "trim_d")

    def tank(self, x, y, z):
        """A water tank on legs."""
        for a, b in ((-34, -34), (34, -34), (-34, 34), (34, 34)): self.box(x + a - 4, x + a + 4, y + b - 4, y + b + 4, z, z + 40, None, "iron", "iron_d")
        r = 46; top = self.ring((x, y, z + 124), r); low = self.ring((x, y, z + 40), r); P = [self.at(*q) for q in top]; Q = [self.at(*q) for q in low]; l, r_ = min(P), max(P); il, ir = P.index(l), P.index(r_); pts = [P[il]] + [(P[il][0], Q[il][1])] + sorted([q for q in Q if q[1] >= Q[il][1]]) + [(P[ir][0], Q[ir][1]), P[ir]]; self.fill2(pts, "white_l"); m = (l[0] + r_[0]) / 2 + (r_[0] - l[0]) * .12; self.fill2([p for p in ([(m, P[il][1])] + [(m, Q[il][1] + (r_[0] - l[0]) * .25)] + sorted([q for q in Q if q[1] >= Q[il][1] and q[0] > m]) + [(P[ir][0], Q[ir][1]), P[ir]])], "white_d"); [self.line2(a, b, "pen") for a, b in zip(pts, pts[1:])]; self.face(top, "white", "pen"); self.face(self.ring((x, y, z + 124), 14), "white_l", "pen")

    # ---- the street
    def lantern(self, x, y, z, size=1.0, tone="o"):
        """A paper lantern, z: its middle. Round, so it looks the same from everywhere."""
        X, Y = self.at(x, y, z); k = self.k * size; W, H = 25 * k, 31 * k; n = 20; e = [(X + W * np.cos(2 * np.pi * i / n) * (1 - .12 * abs(np.sin(2 * np.pi * i / n))), Y + H * np.sin(2 * np.pi * i / n)) for i in range(n)]; a, b, c = ("lamp_o", "lamp_b", "lamp_a") if tone == "o" else ("lamp_r", "lamp_o", "lamp_b"); self.fill2(e, a); self.fill2([(X + (p - X) * .74 - W * .1, Y + (q - Y) * .84) for p, q in e], b)
        for i in range(-2, 3): self.fill2([(X - W * .62, Y + i * H * .30 - 1.6 * k), (X + W * .42, Y + i * H * .30 - 1.6 * k), (X + W * .42, Y + i * H * .30 + 2.4 * k), (X - W * .62, Y + i * H * .30 + 2.4 * k)], c)
        for s in (-1, 1): self.fill2([(X - W * .5, Y + s * H - 3 * k), (X + W * .5, Y + s * H - 3 * k), (X + W * .5, Y + s * H + 3 * k), (X - W * .5, Y + s * H + 3 * k)], "wood_n")
        [self.line2(p, q, "pen") for p, q in zip(e, e[1:] + e[:1])]

    def lamp(self, x, y, h=300, z=0.0, arm=1, r=(190, 120, 62)):
        """A lamp like those of the market: a dark pole with two hanging glasses."""
        self.glow((x + 22 * arm, y - 10, z), r, "c"); self.box(x - 8, x + 8, y - 8, y + 8, z, z + 34, "iron_l", "iron", "iron_d"); self.band((x, y, z + 34), (x, y, z + h), 3.4, "iron"); k = self.k
        for up, out in ((-8, 1.0), (-52, .55)):
            a = self.at(x, y, z + h + up); b = (a[0] + 86 * out * k * arm, a[1] - 34 * out * k); self.fill2([(a[0], a[1] - 3 * k), (b[0], b[1] - 3 * k), (b[0], b[1] + 4 * k), (a[0], a[1] + 4 * k)], "iron"); self.line2((a[0], a[1] - 3 * k), (b[0], b[1] - 3 * k), "pen"); self.line2((a[0], a[1] + 4 * k), (b[0], b[1] + 4 * k), "pen"); X, Y = b[0], b[1] + 14 * k
            self.fill2([(X - 3 * k, Y - 18 * k), (X + 3 * k, Y - 18 * k), (X + 3 * k, Y), (X - 3 * k, Y)], "iron"); g = [(X - 23 * k, Y + 42 * k), (X + 23 * k, Y + 42 * k), (X + 15 * k, Y + 76 * k), (X - 15 * k, Y + 76 * k)]; self.fill2(g, "lamp_m"); self.fill2([(X - 23 * k, Y + 42 * k), (X + 23 * k, Y + 42 * k), (X + 21 * k, Y + 51 * k), (X - 21 * k, Y + 51 * k)], "lamp_d"); self.fill2([(X - 11 * k, Y + 54 * k), (X + 11 * k, Y + 54 * k), (X + 8 * k, Y + 74 * k), (X - 8 * k, Y + 74 * k)], "lamp"); [self.line2((X + q * k, Y + 42 * k), (X + q * .65 * k, Y + 76 * k), "pen") for q in (-23, -8, 8, 23)]
            hood = [(X - 9 * k, Y), (X + 9 * k, Y), (X + 26 * k, Y + 28 * k), (X + 24 * k, Y + 43 * k), (X - 24 * k, Y + 43 * k), (X - 26 * k, Y + 28 * k)]; self.fill2(hood, "iron_d"); self.fill2([(X - 9 * k, Y), (X + 1 * k, Y), (X + 2 * k, Y + 43 * k), (X - 24 * k, Y + 43 * k), (X - 26 * k, Y + 28 * k)], "iron"); [self.line2(p, q, "pen") for p, q in zip(hood, hood[1:] + hood[:1])]; self.fill2([(X - 14 * k, Y + 76 * k), (X + 14 * k, Y + 76 * k), (X + 8 * k, Y + 83 * k), (X - 8 * k, Y + 83 * k)], "iron_d")

    def crate(self, x, y, z=0.0, w=44, d=32, h=26):
        self.box(x, x + w, y, y + d, z, z + h, "gold_d", "gold", "gold_d"); self.on_z(z + h, x + 4, x + w - 4, y + 4, y + d - 4, "wood_e"); self.on_y(y + d, x + 13, x + w - 13, z + h - 10, z + h - 4, "wood_e")

    def bin(self, x, y, z=0.0, r=17, h=42):
        top, low = self.ring((x, y, z + h), r), self.ring((x, y, z), r * .86); P, Q = [self.at(*q) for q in top], [self.at(*q) for q in low]; il, ir = P.index(min(P)), P.index(max(P)); pts = [P[il], Q[il]] + sorted(q for q in Q if q[1] > Q[il][1]) + [Q[ir], P[ir]]; self.fill2(pts, "blue"); m = P[il][0] + (P[ir][0] - P[il][0]) * .6; self.fill2([(m, P[il][1])] + [(m, Q[il][1] + 12 * self.k)] + sorted(q for q in Q if q[1] > Q[il][1] and q[0] > m) + [Q[ir], P[ir]], "blue_d"); [self.line2(a, b, "pen") for a, b in zip(pts, pts[1:])]; self.face(top, "blue_l", "pen"); self.face(self.ring((x, y, z + h), r * .5), "blue", "pen")

    def vending(self, x, y, z=0.0, paint=("blue", "blue_d", "blue_l"), seed=1):
        """A drinks machine that looks down to the left; it lights the ground in front of it."""
        w, d, h = 78, 58, 150; rs = np.random.RandomState(seed); self.glow((x + w / 2, y + d + 44, z), (120, 82, 48), "c"); self.box(x, x + w, y, y + d, z, z + h, paint[2], paint[0], paint[1]); f = y + d; self.on_y(f, x + 7, x + w - 7, z + 66, z + h - 10, "lamp_h", "pen")
        for j, zz in enumerate((112, 90, 69)):
            for i in range(6): a = x + 11 + i * 10; self.on_y(f, a, a + 6, z + zz, z + zz + 15, ("neon_r", "neon_g", "neon_c", "neon_y", "blue_l", "cream")[rs.randint(6)])
            self.lines([(x + 8, f, z + zz - 2), (x + w - 8, f, z + zz - 2)], "iron")
        self.on_y(f, x + 10, x + w - 26, z + 14, z + 32, "iron_d", "pen"); self.on_y(f, x + w - 20, x + w - 9, z + 34, z + 58, "steel_l", "pen")

    def willow(self, x, y, z, h, w, seed=1):
        """A weeping willow: domes of leaves, one before the other, from which the twigs hang down in strands."""
        if not self.seen(x, y, h * 3, w * 2, w): return
        rs = np.random.RandomState(seed); k = self.k; X, Y = self.at(x, y, z); H, W = h * 2.36 * k, w * 1.93 * k; th = 13 * k; self.change(self.ring((x, y, z), w * .24), "s1"); lean = W * .06
        self.fill2([(X - th, Y + 2), (X + th, Y + 2), (X + lean + th * .7, Y - H * .70), (X + lean - th * .7, Y - H * .70)], "bark"); self.fill2([(X + th * .1, Y + 2), (X + th, Y + 2), (X + lean + th * .7, Y - H * .70), (X + lean, Y - H * .70)], "bark_d"); self.line2((X - th, Y), (X + lean - th * .7, Y - H * .70), "pen"); self.line2((X + th, Y), (X + lean + th * .7, Y - H * .70), "pen"); X += lean
        # the domes: across, their top, half their width, how far their strands hang (parts of the crown's width and height); the ones at the back first
        domes = [(-.36, .80, .17, .56), (.37, .78, .16, .54), (0, 1.0, .25, .40), (-.20, .93, .21, .56), (.22, .92, .21, .58), (-.33, .72, .16, .50), (.02, .83, .22, .54), (.34, .70, .15, .48), (-.15, .70, .18, .46), (.17, .67, .17, .44)]
        for i, (cx, top, half, hang) in enumerate(domes):
            shades = ("willow_d", "willow_c", "willow_c", "willow_b") if i < 5 else ("willow_c", "willow_b", "willow_b", "willow_a"); c, R, t = X + cx * W, half * W, Y - top * H; n = max(5, int(R / (6.2 * k))); arch = R * .62; rim = []
            for j in range(-n, n + 1):                                                    # the strands, each a thin leaf shape that starts on the dome
                u = j / n; y0 = t + arch * (1 - np.sqrt(max(0, 1 - u * u * .97))); low = t + H * hang * (.72 + .28 * abs(np.sin(j * 2.1 + seed + i))) * (1 - .22 * abs(u)); b = R / n * rs.uniform(.75, 1.15); px = c + u * R; s = u * R * .10; rim.append((px, y0)); q = shades[0] if u > .55 or (j % 5 == 0) else shades[2] if j % 3 else shades[3]
                self.fill2([(px - b, y0 + b), (px, y0), (px + b, y0 + b), (px + b + s, y0 + (low - y0) * .6), (px + b * .25 + s, low), (px - b * .25 + s, low), (px - b + s, y0 + (low - y0) * .6)], q)
            for j in range(-n, n, 2):                                                     # light on the upper left of the dome
                u = (j + .5) / n
                if u < .30: y0 = t + arch * (1 - np.sqrt(max(0, 1 - u * u * .97))) + 2 * k; px = c + u * R; b = R / n * .55; self.fill2([(px - b, y0 + b), (px, y0), (px + b, y0 + b), (px + b * .3, y0 + H * hang * rs.uniform(.16, .34)), (px - b * .3, y0 + H * hang * .14)], shades[3] if j % 4 else "willow_a")
            [self.line2(p, q, "willow_p") for p, q in zip(rim, rim[1:])]

    def pine_tree(self, x, y, h, w, seed=1):
        self.tree(x, y, h, w, ("pine_a", "pine_b", "pine_c", "pine_d"), "pine_p", seed, leaf=9.0, specks=.02, stem=.085)

    def lowered(self, z, what, *a, **b):
        """Draws something that knows only the ground at z = 0 on a deeper ground."""
        d = z * 2.36 * self.k; whole = int(np.floor(d)); self.oy += whole
        try: what(*a, **b)
        finally: self.oy -= whole

    def tree_low(self, x, y, z, h, w, seed): self.lowered(z, self.tree, x, y, h, w, ("leaf_a", "leaf_b", "leaf_c", "leaf_d"), "leaf_p", seed, leaf=9.0, specks=.02, stem=.075)
    def hedge_low(self, x0, x1, y0, y1, h, z, seed): self.lowered(z, self.hedge, x0, x1, y0, y1, h, seed)
    def van_low(self, x, y, z, long_, wide): self.lowered(z, self.van, x, y, long_, wide, "van", "y")
    def bicycle_low(self, x, y, z, paint): self.lowered(z, self.bicycle, x, y, paint, "y")

    def bench(self, x, y, z):
        """A bench whose back stands towards larger x."""
        self.lowered(z, self.shade, x, x + 40, y, y + 130, 40)
        for q in (y + 12, y + 112): self.box(x + 4, x + 36, q, q + 7, z, z + 36, None, "iron", "iron_d")
        self.box(x, x + 38, y, y + 130, z + 36, z + 41, "wood_l", "wood_m", "wood_n"); self.lines([(x + 13, y, z + 41), (x + 13, y + 130, z + 41)], "wood_e"); self.lines([(x + 26, y, z + 41), (x + 26, y + 130, z + 41)], "wood_e")

    def sown_wall(self, y, x0, x1, z0, z1, tone, n, seed):
        """Short upright strokes on a wall that looks down to the left."""
        rs = np.random.RandomState(seed)
        for x, h in zip(rs.uniform(x0, x1, n), rs.uniform(.1, 1, n) ** 2): a = rs.uniform(5, 12); self.face([(x, y, z0), (x + a * 2, y, z0), (x + a * 1.5, y, z0 + (z1 - z0) * h), (x + a * .6, y, z0 + (z1 - z0) * h)], tone)

    def bricks(self, x0, x1, y0, y1, seed=3):
        """The market's paving goes on: the same stones, 27.5 cm wide and 59.5 long, every row begins somewhere else."""
        rs = np.random.RandomState(seed); i1, i0 = int(np.floor((x1 - 19.5) / 27.5)), int(np.floor((x0 - 19.5) / 27.5)); self.on_z(0, x0, x1, y0, y1, "brick")
        for i in range(i0, i1 + 1):
            a, b = max(x0, 19.5 + i * 27.5), min(x1, 19.5 + (i + 1) * 27.5); y = y0 - rs.uniform(0, 59.5)
            while y < y1:
                p, q = max(y0, y), min(y1, y + 59.5)
                if q > p and rs.rand() < .49: self.on_z(0, a, b, p, q, "brick2")
                if p > y0: self.on_z(0, a, b, p - .8, p + .8, "brick_j")
                y += 59.5
            self.on_z(0, a - .8, a + .8, y0, y1, "brick_j")

    def kerb(self, x0, x1, y, seed=1):
        """The edge of the pavement along the market's street: light stones, below them their dark side."""
        self.on_z(0, x0, x1, y, y + 10, "kerb"); rs = np.random.RandomState(seed); a = x0 + rs.uniform(10, 40)
        while a < x1: self.lines([(a, y, 0), (a, y + 10, 0)], "kerb_j"); a += rs.uniform(42, 47)


# ---- the parts of the quarter, from far to near
def behind(p):
    """The houses behind the market. Between them run narrow lanes."""
    p.on_z(0, -1700, LONG, -2600, 640, "back"); p.sown([(-1200, -2000), (LONG, 0)], "back_l", 900, 3, (18, 4), only=("back",)); p.sown([(-1200, -2000), (LONG, 0)], "back_d", 700, 4, (14, 4), only=("back",))
    for y0, y1 in ((-172, -22), (-760, -620), (-1340, -1200)): p.on_z(0, -1700, LONG, y0, y1, "road"); p.sown([(-1200, y0), (LONG, y1)], "road_l", 160, 5, (15, 3), only=("road",)); p.lines([(-1700, y1, 0), (LONG, y1, 0)], "back_l"); p.lines([(-1700, y0, 0), (LONG, y0, 0)], "back_d")
    p.haze = .68
    p.house(-60, 300, -1760, -1390, 310, "mauve", "roof2", "y", seed=21); p.block(380, 720, -1770, -1390, 600, "slate", 22, 3); p.house(800, 1180, -1760, -1400, 310, "grey", "roof3", "x", seed=23)
    p.haze = .56
    p.house(-330, 50, -1160, -800, 310, "slate", "roof2", "x", seed=31); p.block(130, 480, -1170, -790, 560, "dark", 32, 3); p.house(560, 900, -1160, -800, 320, "sand", "roof3", "y", seed=33); p.pole(955, -780, 620); p.house(1010, 1380, -1150, -790, 300, "grey", "roof", "x", seed=34); p.block(1460, 1800, -1160, -800, 420, "mauve", 35, 2)
    p.haze = .42
    p.house(-420, -60, -580, -220, 310, "mauve", "roof", "y", seed=41); p.house(40, 400, -580, -210, 320, "grey", "roof2", "x", seed=42); p.pole(446, -196, 600)
    p.house(500, 820, -580, -220, 310, "sage", "roof3", "y", seed=43); p.shrub(862, -240, 80, 80, ("leaf_a", "leaf_b", "leaf_c", "leaf_d"), seed=45); p.house(900, 1270, -570, -220, 300, "slate", "roof", "x", seed=44); p.cooler(930, -214)
    p.haze = .30
    shrine(p, 1360, -560)
    p.bin(1300, -196); p.bin(1336, -190); p.crate(1230, -205); p.crate(1232, -205, 26)
    p.haze = 0


def shrine(p, x, y):
    """A small open place at the end of the lane: an old tree with a rope around it, a little wooden house, two stone lanterns."""
    p.on_z(0, x, LONG, y, y + 370, "soil"); p.sown([(x, y), (LONG, y + 370)], "grass", 260, 71, (15, 4), only=("soil",)); p.sown([(x, y), (LONG, y + 370)], "back_l", 120, 72, (7, 3), only=("soil",)); p.on_z(0, x + 210, x + 300, y + 120, y + 370, "stone"); [p.lines([(x + 210, y + q, 0), (x + 300, y + q, 0)], "stone_j") for q in range(160, 370, 42)]
    p.pine_tree(x + 60, y + 60, 430, 330, 73)
    # the little house on its stone foot
    a, b = x + 175, y + 20; p.box(a - 16, a + 176, b - 10, b + 116, 0, 22, "stone_l", "stone", "stone_d"); p.box(a, a + 160, b, b + 90, 22, 150, None, "wood_l", "wood_m"); p.lattice("y", b + 90, a + 44, a + 116, 30, 118, 8, 5, 2); [p.on_y(b + 90, a + q, a + q + 8, 22, 150, "wood_m", "pen") for q in (0, 34, 118, 152)]; p.on_y(b + 90, a, a + 160, 124, 134, "wood_m", "pen"); p.gable(a, a + 160, b, b + 90, 150, 58, "roof3", "wood", "x", 26, 18); p.box(a + 30, a + 130, b + 92, b + 116, 0, 11, "stone_l", "stone", "stone_d"); p.lantern(a + 22, b + 104, 128, .8); p.lantern(a + 140, b + 104, 128, .8); p.glow((a + 80, b + 150, 0), (130, 84), "l")
    for q in (x + 188, x + 322): stone_lantern(p, q, y + 230)
    # its gate towards the lane
    for q in (x + 196, x + 314): p.box(q - 7, q + 7, y + 348, y + 362, 0, 178, "red", "red", "red_d")
    p.box(x + 176, x + 334, y + 350, y + 360, 138, 150, "red", "red", "red_d"); p.box(x + 160, x + 350, y + 346, y + 364, 176, 194, "red_d", "red", "red_d"); p.box(x + 156, x + 354, y + 344, y + 366, 194, 201, "iron_l", "iron", "iron_d")
    p.shrub(x + 420, y + 40, 100, 130, ("leaf_a", "leaf_b", "leaf_c", "leaf_d"), seed=74); p.shrub(x + 440, y + 330, 70, 120, ("leaf_a", "leaf_b", "leaf_c", "leaf_d"), seed=75)


def stone_lantern(p, x, y, z=0.0, on=2):
    p.box(x - 15, x + 15, y - 15, y + 15, z, z + 10, "stone_l", "stone", "stone_d"); p.box(x - 7, x + 7, y - 7, y + 7, z + 10, z + 62, None, "stone", "stone_d"); p.box(x - 16, x + 16, y - 16, y + 16, z + 62, z + 70, "stone_l", "stone", "stone_d"); p.box(x - 11, x + 11, y - 11, y + 11, z + 70, z + 92, None, "stone", "stone_d"); p.on_y(y + 11, x - 6, x + 6, z + 73, z + 89, "lit_n" if on else "glass"); p.on_x(x + 11, y - 6, y + 6, z + 73, z + 89, "lit_nd" if on else "glass_d")
    top = (x, y, z + 118); r = 22; c = [(x - r, y - r, z + 92), (x + r, y - r, z + 92), (x + r, y + r, z + 92), (x - r, y + r, z + 92)]; p.face([c[3], c[2], top], "stone", "pen"); p.face([c[1], c[2], top], "stone_d", "pen"); p.face([c[3], c[0], top], "stone_l", "pen"); p.glow((x, y, z), (52,), "w") if on else None


def west(p):
    """The market's street goes on at its far end, without stalls."""
    p.on_z(0, -1700, 0, 60, 638, "pave"); p.on_z(0, -1700, 0, 955, WIDE, "pave"); p.bricks(-1500, 0, 638, 945); p.kerb(-1500, 0, 621); p.on_z(0, -1500, 0, 631, 638, "kerb_d"); p.kerb(-1500, 0, 945, 2)
    p.sown([(-1400, 470), (0, 620)], "pave_l", 60, 8, (26, 6), only=("pave",)); p.sown([(-1400, 960), (0, 1290)], "pave_l", 90, 9, (30, 7), only=("pave",)); p.sown([(-1400, 470), (0, 1290)], "pave_j", 80, 10, (9, 3), only=("pave",))
    p.on_z(0, -36, 0, 479, WIDE, "kerb"); [p.lines([(-36, y, 0), (0, y, 0)], "kerb_j") for y in range(500, 1290, 40)]; p.on_z(0, -39, -36, 479, WIDE, "kerb_d"); p.on_z(0, -36, 0, 631, 638, "kerb_d")   # a row of light stones where the market begins
    # a closed shop, an alley, a tavern with its lantern, a house with a shutter
    p.haze = .10
    p.house(-1500, -1130, 80, 470, 310, "slate", "roof", "y", seed=54)
    p.house(-1060, -660, 80, 470, 300, "sage", "roof2", "x", seed=51, front=False); p.pane("y", 470, -1010, -900, 206, 280, 2, 1, curtain=1); p.pane("y", 470, -820, -710, 206, 280, 2, 0); p.shutter("y", 470, -1030, -880, 138); p.shutter("y", 470, -850, -700, 138); p.sign("y", 470, -1036, -694, 158, 188, "trim_l", "iron", 7, 5)
    p.on_z(0, -640, -560, 80, 470, "back"); p.bin(-612, 440); p.bin(-578, 452); p.crate(-630, 380); p.crate(-628, 380, 26); p.cooler(-640, 300, 0, "x")
    p.house(-540, -90, 70, 470, 320, "grey", "roof", "y", seed=52, front=False, base=62); p.lattice("y", 470, -430, -200, 214, 286, 12, 3, 1, 3); p.entrance("y", 470, -290, -196, 146, 1); p.lattice("y", 470, -480, -330, 70, 138, 8, 3, 1); p.awning("y", 470, -540, -90, 196, 64, 34); p.cloth(500, -306, -180, 118, 150, "red_d", "cream", 4); p.sign("y", 520, -470, -340, 176, 208, "gold", "wood_e", 9, 6, "gold_d"); p.lantern(-110, 528, 128, 1.1, "r"); p.lantern(-520, 528, 128, 1.1, "r"); p.glow((-243, 545, 0), (150, 100, 58), "w", squash=.62); p.vending(-86, 418, seed=3); p.crate(-440, 486); p.crate(-392, 490); p.crate(-438, 486, 26)
    p.haze = 0
    p.lamp(-640, 596, arm=1); p.lamp(-430, 990, arm=1); p.lamp(-1080, 990)
    # the railing above the canal
    p.box(-1700, 0, WIDE - 22, WIDE, 0, 12, "stone_l", "stone", "stone_d"); p.rail([(x, WIDE - 11, 12) for x in range(-1512, 0, 125)], 72, 15, "iron_l", "iron")
    for x, s in ((-330, 91), (-760, 92)): p.willow(x, 1180, 0, 340, 300, s)
    # the end of the market: lanterns on a rope across the street
    a, b = (-70, 600), (-70, 990)
    for q in (a, b): p.box(q[0] - 7, q[0] + 7, q[1] - 7, q[1] + 7, 0, 306, "wood_l", "wood_n", "wood_e")
    p.wire((a[0], a[1], 300), (b[0], b[1], 300), 16, "wood_e"); n = 6
    for i in range(n): t = (i + .5) / n; p.lantern(a[0], a[1] + (b[1] - a[1]) * t, 300 - 16 * 4 * t * (1 - t) - 20, .92, "o" if i % 2 else "r")


def beyond_gate(p):
    """The road at the foot of the gate, with a crossing that leads to it."""
    z = LOW; p.on_x(LONG, -2600, 0, z, 0, "edge"); p.on_z(z, LONG, 2046, -2600, WIDE + 40, "walk"); p.on_z(z, 2046, 2492, -2600, 3300, "road"); p.on_z(z, 2492, 3400, -2600, 3300, "walk")
    p.slabs(LONG, 2040, -1500, WIDE, 54, 54, "walk", "walk_j", z, .5); p.slabs(2504, 2700, -900, 2400, 54, 54, "walk", "walk_j", z, .5)
    for x, d in ((2046, 1), (2480, -1)): p.on_z(z, x, x + 12, -2600, 3300, "kerb"); [p.lines([(x, y, z), (x + 12, y, z)], "kerb_j") for y in range(-1500, 2400, 60)]; p.lines([(x + (12 if d > 0 else 0), -2600, z), (x + (12 if d > 0 else 0), 3300, z)], "kerb_d"); p.lines([(x + (13 if d > 0 else -1), -2600, z), (x + (13 if d > 0 else -1), 3300, z)], "kerb_d")
    a = [(2058, -1200), (2480, 2400)]; p.sown(a, "road_l", 620, 81, (15, 4), z, only=("road",)); p.sown(a, "road_d", 520, 82, (12, 3), z, only=("road",))
    [p.on_z(z, x, x + 7, y0, y1, "line_d") for x in (2076, 2452) for y0, y1 in ((-1500, 560), (1010, 2400))]
    [p.on_z(z, 2090 + i * 82, 2090 + i * 82 + 44, 636, 946, "line") for i in range(5)]; [p.on_z(z, x0, x1, y, y + 16, "line_d") for x0, x1, y in ((2270, 2452, 566), (2076, 2264, 1000))]
    p.sown([(2080, 620), (2460, 960)], "road_l", 46, 83, (10, 3), z, only=("line",))
    p.face(p.ring((2200, 380, z), 31), "walk_j", "pen_f"); p.face(p.ring((2200, 380, z), 23), "road_d", "pen_f"); p.face(p.ring((1962, 210, z), 27), "road_d", "pen_f"); p.on_z(z, 2060, 2078, 1100, 1160, "iron_d", "kerb_j")
    # the pink of the gate's letters on the paving, the lamps at the crossing
    p.change([(LONG, 610, z), (2060, 640, z), (2060, 950, z), (LONG, 975, z)], "p1"); p.change([(LONG, 655, z), (1990, 676, z), (1990, 912, z), (LONG, 930, z)], "p2")
    p.lamp(2526, 590, 300, z, -1)
    p.tree_low(2640, 340, z, 330, 300, 84); p.tree_low(2640, 960, z, 330, 300, 85); p.hedge_low(2700, 2760, -300, 2300, 70, z, 86); p.bench(2600, 610, z)
    p.bicycle_low(2006, 1000, z, "red"); p.bicycle_low(2010, 1130, z, "blue_l"); p.van_low(2300, 236, z, 300, 128)


def canal(p):
    """The wall under the market's edge, the water and what mirrors itself in it."""
    x0, x1 = -1700, 2046; w = WATER; yb = BANK; p.on_z(w, x0, 3300, WIDE, yb + 60, "water")
    # the wall
    p.on_y(WIDE, x0, 0, w, 0, "stone", "pen"); p.blocks("y", WIDE, x0, x1, w, LOW, 27, 78, "stone"); p.blocks("y", WIDE, x0, 0, LOW, 0, 31, 90, "stone"); p.on_y(WIDE, x0, x1, w, w + 9, "moss"); p.sown_wall(WIDE, x0, x1, w + 8, w + 26, "moss", 520, 101); p.on_y(WIDE, x0, x1, LOW - 9, LOW, "stone_d")
    for x in (330, 1060, 1640): p.face(p.ring((x, WIDE, w + 52), 19, "y"), "stone_j", "pen"); p.face(p.ring((x, WIDE, w + 50), 14, "y"), "water_e")
    # its mirror image lies on the water as a dark band, further out the sky
    d = (LOW - w) * 2.36 / 1.93; p.on_z(w, x0, 3300, WIDE, WIDE + d, "water_d"); p.on_z(w, x0, 3300, WIDE, WIDE + 13, "water_e")
    rs = np.random.RandomState(102); k = p.k
    def dash(X, Y, half, tone, h=2.2): p.fill2([(X - half * k, Y - h * .4 * k), (X - half * .6 * k, Y - h * k), (X + half * .7 * k, Y - h * k), (X + half * k, Y - h * .2 * k), (X + half * .5 * k, Y + h * k), (X - half * .5 * k, Y + h * k)], tone)
    for tone, n, size in (("water_l", 900, 26), ("water_d", 420, 22), ("water_m", 170, 16)):
        for x, y in zip(rs.uniform(-900, 2300, n), rs.uniform(WIDE + d * (.96 if tone == "water_d" else 1.04), yb + 40, n)): X, Y = p.at(x, y, w); dash(X, Y, size * rs.uniform(.5, 1.5), tone)
    for x, y in zip(rs.uniform(-900, 2300, 190), rs.uniform(WIDE + 24, WIDE + d, 190)): X, Y = p.at(x, y, w); dash(X, Y, rs.uniform(10, 30), "water")
    # the lanterns of the five stands: every light hangs upside down below the water's surface, drawn out and broken by the waves
    def mirrored(X, Y, y):
        """Where the image of something lies that the game shows at this point and that hangs y centimetres down the street's side."""
        x = X / 1.93 + y; z = ((x + y) * .965 - Y) / 2.36; return p.at(x, y, 2 * w - z)
    for X0, Y0 in ((-1932, 735), (-1428, 1015), (-944, 1283), (60, 1779), (548, 2019)):
        for i in range(15):
            r, c = divmod(i, 5); a, b = mirrored(X0 + 72 * c - (4 if r else 0), Y0 + 36 * c + (0, 118, 222)[r], 1188); hot = (i * 2 + r) % 3; n = 9
            for j in range(-n, n + 1):
                f = 1 - abs(j) / (n + 1); q = rs.uniform(-1, 1); dash(a + q * (3 + 9 * (1 - f)) * k, b + j * 6.4 * k, (26 * f + 4) * rs.uniform(.62, 1.1), ("mir_a" if f > .62 and hot else "mir_b") if f > .3 else "mir_c", 2.3)
    # the blue lamps of the street
    for X, Y in ((-1550, 558), (-801, 932), (-78, 1332), (681, 1706)):
        for dx, dy in ((-40, 40), (40, -40)):
            a, b = mirrored(X + dx, Y + dy, 962)
            for j in range(-7, 8): dash(a + rs.uniform(-5, 5) * k, b + j * 7 * k, rs.uniform(5, 13) * (1 - abs(j) / 10), "mir_k" if abs(j) < 3 else "mir_n", 2)
    boat(p, 470, 1352, dash, rs)



def boat(p, x, y, dash, rs):
    """A roofed boat at its mooring: a long low hull, paper windows with light behind them, lanterns along the eaves."""
    w = WATER; L, B = 560, 150; k = p.k; p.change([(x - 6, y + B - 10, w), (x + L + 40, y + B - 10, w), (x + L + 20, y + B + 30, w), (x + 8, y + B + 30, w)], "s2")
    hull = [(0, 34), (-46, 52), (-30, 6), (12, 0), (L - 10, 0), (L + 34, 8), (L + 62, 58), (L, 34)]                     # the outline of its side
    p.face([(x, y, w + 34), (x + L, y, w + 34), (x + L, y + B, w + 34), (x, y + B, w + 34)], "wood_l", "pen"); m = y + B / 2
    p.face([(x + L, y, w + 34), (x + L + 62, m - 16, w + 58), (x + L + 62, m + 16, w + 58), (x + L, y + B, w + 34)], "wood_l", "pen"); p.face([(x, y, w + 34), (x - 46, m - 20, w + 52), (x - 46, m + 20, w + 52), (x, y + B, w + 34)], "wood_l", "pen")
    p.face([(x - 46, m + 20, w + 52), (x, y + B, w + 34), (x + L, y + B, w + 34), (x + L + 62, m + 16, w + 58), (x + L + 34, m + 30, w + 8), (x + L - 10, y + B - 6, w), (x + 12, y + B - 6, w), (x - 30, m + 26, w + 6)], "wood_n", "pen"); p.face([(x + L + 62, m - 16, w + 58), (x + L + 62, m + 16, w + 58), (x + L + 34, m + 30, w + 8), (x + L + 34, m - 20, w + 8)], "wood_e", "pen")
    p.lines([(x, y + B, w + 24), (x + L, y + B, w + 24), (x + L + 54, m + 20, w + 44)], "gold_d")
    # the cabin
    a, b, c, d = x + 40, x + L - 70, y + 16, y + B - 16; p.box(a, b, c, d, w + 34, w + 132, None, "wood_m", "wood_n"); n = 6
    for i in range(n): q = a + 6 + (b - a - 12) * i / n; p.lattice("y", d, q, q + (b - a - 12) / n - 5, w + 62, w + 116, 4, 3, 1 if i in (1, 4) else 2, 1)
    p.lattice("x", b, c + 18, d - 18, w + 38, w + 112, 6, 4, 2); p.on_y(d, a, b, w + 40, w + 58, "wood_n", "pen")
    e = 22; p.box(a - e, b + e, c - e, d + e, w + 132, w + 139, "roof2", "fascia", "fascia_d"); p.box(a - 6, b + 6, c - 4, d + 4, w + 139, w + 146, "roof2", "roof2_s", "roof2_b"); [p.lines([(q, c - 4, w + 146), (q, d + 4, w + 146)], "roof2_s") for q in np.arange(a + 40, b, 46)]
    for i in range(8): q = a - 4 + (b - a + 8) * i / 7; p.lantern(q, d + e - 2, w + 118, .62, "r" if i & 1 else "o")
    for i in range(3): p.lantern(b + e - 2, c + (d - c) * i / 2, w + 118, .62, "o" if i & 1 else "r")
    # its light on the water, the rope to the wall
    for i in range(n):
        q = a + 6 + (b - a - 12) * (i + .5) / n; X, Y = p.at(q, d + 74, w)
        for j in range(7): dash(X + rs.uniform(-10, 10) * k, Y + (j * 11 - 20) * k, rs.uniform(12, 30) * (1 - j / 9), "mir_a" if j < 2 else "mir_b" if j < 5 else "mir_c", 2.4)
    p.wire((x - 40, m, w + 52), (x - 96, WIDE, w + 84), 10, "gold_d"); p.face(p.ring((x - 96, WIDE, w + 82), 7, "y"), "iron_d", "pen"); p.wire((x + L + 60, m, w + 56), (x + L + 110, WIDE, w + 84), 10, "gold_d"); p.face(p.ring((x + L + 110, WIDE, w + 82), 7, "y"), "iron_d", "pen")


def far_bank(p):
    """The other side of the canal: a promenade with willows."""
    z = LOW; y = BANK; p.on_z(z, -1700, 3300, y, 4200, "walk"); p.on_z(z, -1700, 3300, y, y + 30, "stone_l", "pen"); [p.lines([(x, y, z), (x, y + 30, z)], "stone_j") for x in range(-300, 2300, 88)]
    p.slabs(300, 1700, y + 30, y + 250, 54, 54, "walk", "walk_j", z, .5); p.on_z(z, -1700, 3300, y + 250, y + 262, "kerb"); p.on_z(z, -1700, 3300, y + 262, 4200, "grass"); a = [(500, y + 262), (1500, 2700)]; p.sown(a, "grass_l", 420, 111, (22, 5), z, only=("grass",)); p.sown(a, "grass_d", 260, 112, (16, 4), z, only=("grass",))
    p.rail([(x, y + 18, z) for x in range(300, 1700, 125)], 72, 15, "iron_l", "iron")
    p.willow(500, y + 130, z, 330, 300, 113); p.lamp(735, y + 96, 280, z); p.bench(850, y + 180, z); p.lamp(1130, y + 96, 280, z); p.willow(1330, y + 120, z, 300, 280, 114)


def draw(box, k, t=None):
    t = t or tones(); p = Quarter(t, box, k, "back"); behind(p); west(p); beyond_gate(p); canal(p); far_bank(p); return p


if __name__ == "__main__":
    import sys, time
    from PIL import Image
    a = time.time(); box = [float(v) for v in sys.argv[2:6]]; k = float(sys.argv[6]); look = int(sys.argv[7]) if len(sys.argv) > 7 else 0; t = tones(); p = draw(box, k, t); Image.fromarray(np.clip(t.colours(look)[p.px] + .5, 0, 255).astype(np.uint8)).save(sys.argv[1]); print(p.px.shape, len(t.table), "materials", round(time.time() - a, 1), "s")
