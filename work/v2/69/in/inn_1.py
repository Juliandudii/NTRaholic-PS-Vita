"""The hot spring inn and the valley around it, at night.

Centimetres; x = y = 0 is the far corner of the wing with the rooms (behind the wall with the television), x runs towards the corridor and the
baths (down to the right), y along the wing (down to the left), z = 0 the floor of the baths. The game shows single rooms of this house and
nothing else; measured on its pictures they fit together: the rooms and the corridor in front of them are the upper floor of one wing,
18 metres long, and the wall behind the baths stands exactly below the corridor's front edge.

Two pictures of it: "inn" for the upper floor - it is cut open there and one sees how the floor goes on in the dark - and "bath" with the
roof on. The wing stands on a terrace above a river; behind it rises a wood, beside it stands the main house, a bridge leads to the other bank."""
import numpy as np
from land import rgb
import market
from market import Quarter

FLOOR = 263.4; SLAB = 15.25                                        # the upper floor
DEEP, FRONT, LONG = 401.5, 551.0, 1817.0                           # rooms from 0 to DEEP, the corridor up to FRONT
BATH = (551.0, 1179.0, 870.0, 1866.0)                             # the ground of the baths
EDGE_X, EDGE_Y = 1262.0, 1958.0; WATER = -210.0; BANK = 2060.0     # the terrace ends there; the river, its other bank
ROOM = 456.5                                                      # from one room to the next
AT = (7.12, 8.56, .01)


def high(x, y):
    """How high something at this place may be without reaching into a room or a bath the game shows."""
    upper = FLOOR - SLAB + .818 * (x - FRONT); bath = -SLAB + .818 * max(x - BATH[1], y - BATH[3]); return min(upper, bath) if y > BATH[2] else upper


def slope(x):
    """The hill behind the house."""
    return max(0.0, (-430 - x) * .34)


def tones():
    t = market.tones(); A = t.add
    for n, c in (("fir_a", "2f4c48"), ("fir_b", "233b3b"), ("fir_c", "1a2d31"), ("fir_d", "132228"), ("fir_p", "0f1a20"), ("wood_soil", "1d2a2c"), ("wood_soil_l", "24343402"[:6])): A(n, c)
    for n, c in (("terrace", "4a4f5c"), ("terrace_l", "555b69"), ("terrace_j", "3a3e4b"), ("gravel", "5a5d69"), ("gravel_l", "666a77"), ("gravel_d", "4b4e5a"), ("moss_l", "3d5145"), ("moss_m", "33453d"), ("moss_d", "2a3a35"), ("wall_s", "4b5060"), ("wall_s_l", "585e70"), ("wall_s_d", "363a49"), ("wall_s_j", "262937"), ("wall_sd", "363a4a"), ("wall_sd_l", "404558"), ("wall_sd_d", "2a2d3b"), ("wall_sd_j", "1d202c")): A(n, c)
    for n, c in (("river", "17323f"), ("river_l", "204655"), ("river_m", "2d5e6c"), ("river_d", "112631"), ("river_e", "0d1c26"), ("foam", "7fa5a8"), ("foam_d", "4d7a82")): A(n, c)
    for n, c in (("rock_l", "7d8390"), ("rock", "5f6473"), ("rock_d", "434758"), ("rock_e", "2f3240")): A(n, c)
    for n, c in (("tile", "343a55"), ("tile_n", "282d45"), ("tile_b", "232740"), ("tile_d", "272b43"), ("tile_m", "1e2136"), ("tile_c", "454c6a"), ("plaster", "8d8c98"), ("plaster_d", "5f6079"), ("beam", "3d2f33"), ("beam_d", "2c2228"), ("beam_l", "54413f")): A(n, c)
    for n, c in (("mat", "3a4137"), ("mat_l", "434b3e"), ("mat_e", "262f2c"), ("plank", "3e322f"), ("plank_l", "483a35"), ("plank_j", "2e2524"), ("stub", "3c3f4d"), ("stub_l", "4a4e5e"), ("bamboo", "6f7457"), ("bamboo_d", "4c5344"), ("bamboo_e", "343b34"), ("rail_r", "a83b36"), ("rail_rl", "c4524a"), ("rail_rd", "6f2528"), ("cloth_w", "b9bac6"), ("cloth_wd", "9a9cb0")): A(n, c)
    for n, c in (("hot", "3f8f8c"), ("hot_l", "57ab a4".replace(" ", "")), ("hot_d", "2e6e70"), ("hot_e", "24575c")): A(n, c)
    return t


class Inn(Quarter):
    # ---- trees of the hill
    def cedar(self, x, y, z, h, w, seed=1):
        """A tall conifer: skirts of drooping branches, one above the other, the left side in the moonlight."""
        X, Y = self.at(x, y, z); k = self.k; H, W = h * 2.36 * k, w * 1.93 * k
        if X + W < 0 or X - W > self.w or Y < 0 or Y - H > self.h: return
        rs = np.random.RandomState(seed); th = max(1.5, W * .045); self.fill2([(X - th, Y + 1), (X + th, Y + 1), (X + th * .6, Y - H * .3), (X - th * .6, Y - H * .3)], "bark_d"); n = max(6, int(h / 78)); out = []
        for i in range(n):                                        # from the lowest skirt to the tip
            t = i / n; top = Y - H * min(1, (.17 + .83 * (i + 1.75) / (n + .75))); low = Y - H * (.10 + .83 * t); r = W * .5 * (1 - t) ** .82 * rs.uniform(.92, 1.07) + W * .035; m = max(4, int(5 + r / (9 * k))); left, right = [], []
            for j in range(m + 1):
                u = j / m; drop = r * .20 * np.sin(u * np.pi * .5) + rs.uniform(-.5, .5) * r * .05; q = (X + (u * 2 - 1) * r, low - r * .30 * (1 - abs(u * 2 - 1)) * 0 + (abs(u * 2 - 1)) * -r * .16 + (r * .13 if j % 2 else 0)); left.append(q)
            tip = (X + rs.uniform(-.03, .03) * W, top); shape = [tip] + left[::-1]; self.fill2(shape, "fir_c"); c = X + r * .10; lit = [tip] + [p for p in left[::-1] if p[0] <= c] ; lit = [tip, (c, low)] + [p for p in left[::-1] if p[0] <= c]; self.fill2(lit, "fir_b")
            edge = [p for p in left if p[0] <= X - r * .28]
            if len(edge) > 1: a, b = edge[0], edge[-1]; self.fill2([(X - r * .05, top + (low - top) * .30), a, (a[0] + r * .16, a[1] + r * .05), (X - r * .30, low - (low - top) * .10)], "fir_a")
            self.fill2([(X + r * .35, low - (low - top) * .30), left[-1], (X + r * .45, low + r * .03)], "fir_d"); [self.line2(p, q, "fir_p") for p, q in zip(left, left[1:])]; self.line2(tip, left[0], "fir_p"); self.line2(tip, left[-1], "fir_p")

    def rock(self, x, y, z, w, h, seed=1, foam=False):
        """A boulder: three flat sides."""
        X, Y = self.at(x, y, z); k = self.k; W, H = w * 1.93 * k * .5, h * 2.36 * k + w * .25 * k
        if X + W < -8 or X - W > self.w + 8 or Y < -8 or Y - H > self.h: return
        rs = np.random.RandomState(seed); a = np.linspace(0, 2 * np.pi, 11, endpoint=False) + rs.uniform(-.14, .14, 11); r = rs.uniform(.86, 1.08, 11); p = [(X + np.cos(t) * W * q, Y - H * .42 + np.sin(t) * (H * .58 if np.sin(t) < 0 else H * .46) * q) for t, q in zip(a, r)]
        if foam: self.fill2([(X + np.cos(t) * W * 1.22, Y - H * .04 + np.sin(t) * W * .44) for t in np.linspace(0, 2 * np.pi, 15, endpoint=False)], "foam_d"); self.fill2([(X + np.cos(t) * W * 1.10, Y - H * .05 + np.sin(t) * W * .38) for t in np.linspace(0, 2 * np.pi, 15, endpoint=False)], "foam")
        self.fill2(p, "rock"); m = (X + W * rs.uniform(-.06, .16), Y - H * rs.uniform(.50, .60)); lo = [q for q in p if q[1] > m[1] - H * .05]; r_ = [q for q in p if q[0] > m[0] and q[1] > Y - H * .82]
        up = [q for q in p if q[1] < m[1] + H * .02]
        if len(r_) > 1: r_.sort(key=lambda q: np.arctan2(q[1] - m[1], q[0] - m[0])); self.fill2([m] + r_, "rock_d")
        if len(up) > 1: up.sort(key=lambda q: np.arctan2(q[1] - m[1], q[0] - m[0])); self.fill2([m] + up, "rock_l"); self.fill2([m] + [q for q in up if q[0] > m[0] + W * .1], "rock")
        [self.line2(q, s, "pen") for q, s in zip(p, p[1:] + p[:1])]

    def masonry(self, side, at, a0, a1, z0, z1, seed=1, size=62):
        """A wall of rough stones without mortar."""
        d = "wall_s" if side == "y" else "wall_sd"; self.on(side, at, a0, a1, z0, z1, d, "pen"); rs = np.random.RandomState(seed); P = (lambda a, z: (a, at, z)) if side == "y" else (lambda a, z: (at, a, z)); rows = max(2, round((z1 - z0) / (size * .62))); s = (z1 - z0) / rows
        for i in range(rows):
            z = z0 + i * s; a = a0 - rs.uniform(0, size)
            while a < a1:
                w = size * rs.uniform(.7, 1.45); b, c = max(a0, a), min(a1, a + w)
                if c - b > 8:
                    e = min(5, s * .14); q = [(b + 2, z + 2 + rs.uniform(0, e)), (c - 2, z + 2 + rs.uniform(0, e)), (c - 2 - rs.uniform(0, e), z + s - 2), (b + 2 + rs.uniform(0, e), z + s - 2)]; self.face([P(*v) for v in q], d + ("_l" if rs.rand() < .34 else "_d" if rs.rand() < .30 else "")); self.lines([P(*v) for v in q + q[:1]], d + "_j")
                a += w

    def bamboo(self, side, at, a0, a1, h, z=0.0):
        """A bamboo fence: poles side by side, three rods across."""
        P = (lambda a, q: (a, at, z + q)) if side == "y" else (lambda a, q: (at, a, z + q)); d = "bamboo" if side == "y" else "bamboo_d"; self.on(side, at, a0, a1, z, z + h, d, "pen"); [self.lines([P(a, 0), P(a, h)], "bamboo_e") for a in np.arange(a0 + 9, a1 - 3, 9)]; [self.on(side, at, a0, a1, z + h * q - 3, z + h * q + 3, "beam_l" if side == "y" else "beam", "pen") for q in (.14, .52, .90)]

    def tiles(self, eave, ridge, tone, courses=0): self.tiled(eave, ridge, courses, tone, tone + "_n" if tone + "_n" in self.t.names else "tile_m", 40)

    def skirt(self, side, at, a0, a1, z, out=70, drop=36, ends=(True, True)):
        """The small roof that runs around a house between two storeys."""
        P = (lambda a, o, z: (a, at + o, z)) if side == "y" else (lambda a, o, z: (at + o, a, z)); t = "tile" if side == "y" else "tile_d"; self.tiled((P(a0, out, z - drop), P(a1, out, z - drop)), (P(a0, 0, z), P(a1, 0, z)), 3, t, "tile_n" if side == "y" else "tile_m", 40); self.face([P(a0, out, z - drop), P(a1, out, z - drop), P(a1, out, z - drop - 7), P(a0, out, z - drop - 7)], "beam_l" if side == "y" else "beam", "pen")

    def torii(self, x, y, z, w=230, h=250):
        """The red gate at the foot of the stairs; one walks through it along x."""
        for q in (y - w / 2, y + w / 2): self.box(x - 9, x + 9, q - 9, q + 9, z, z + h, None, "rail_r", "rail_rd"); self.box(x - 12, x + 12, q - 12, q + 12, z, z + 22, "iron_l", "iron", "iron_d")
        self.box(x - 6, x + 6, y - w * .62, y + w * .62, z + h * .74, z + h * .74 + 14, "rail_rl", "rail_r", "rail_rd"); self.box(x - 9, x + 9, y - w * .72, y + w * .72, z + h, z + h + 20, "rail_rl", "rail_r", "rail_rd"); self.box(x - 12, x + 12, y - w * .75, y + w * .75, z + h + 20, z + h + 28, "iron_l", "iron", "iron_d")

    def lantern_stone(self, x, y, z=0.0, on=2): market.stone_lantern(self, x, y, z, on)


# ---- the parts, from far to near
def hill(p):
    """The wood behind the house, on a slope, and the stairs to a small shrine."""
    x0 = -4200; p.face([(-430, -5200, 0), (-430, 5200, 0), (x0, 5200, slope(x0)), (x0, -5200, slope(x0))], "wood_soil"); p.on_z(0, -430, 0, -5200, 5200, "moss_d"); rs = np.random.RandomState(5); trees = []
    for i, x in enumerate(np.arange(-3300, -430, 215)):
        for y in np.arange(-3300 + (i % 2) * 120, 4300, 245):
            a, b = x + rs.uniform(-70, 70), y + rs.uniform(-80, 80)
            if 1010 < b < 1330 and a > -1750 or -1750 < b < -330 and a > -560: continue
            trees.append((a, b, rs.uniform(560, 900), rs.uniform(250, 330), rs.randint(1 << 30)))
    q = 0; steps = [(x, 1090, 1250) for x in np.arange(-1650, -430, 46)]
    for x, y, h, w, s in sorted(trees, key=lambda v: v[0] + v[1]):
        while q < len(steps) and steps[q][0] + 1250 < x + y: step(p, *steps[q]); q += 1
        far = np.clip((-x - 500) / 2600, 0, 1); p.haze = round(float(far) * .5 / .08) * .08; p.cedar(x, y, slope(x), h, w, s)
    p.haze = 0
    for s in steps[q:]: step(p, *s)


def step(p, x, y0, y1):
    """One step of the stairs up the hill, with a lantern beside every sixth."""
    z = slope(x + 46); p.haze = round(float(np.clip((-x - 500) / 2600, 0, 1)) * .5 / .08) * .08; p.box(x, x + 46, y0, y1, z - 16, z, "terrace_l", "terrace", "terrace_j"); i = int(round((x + 1650) / 46))
    if i % 6 == 3: p.lantern_stone(x + 20, y0 - 34, z); p.lantern_stone(x + 20, y1 + 34, z)
    p.haze = 0


def main_house(p):
    """The main house of the inn, beside the wing: two storeys, a roof of tiles, lit windows."""
    x0, x1, y0, y1 = -330, 470, -1720, -470; h = 520; p.shade(x0, x1, y0, y1, h); p.on_y(y1, x0, x1, 0, h, "plaster", "pen"); p.on_x(x1, y0, y1, 0, h, "plaster_d", "pen"); f = 262
    p.masonry("y", y1, x0, x1, 0, 34, 11, 50); p.masonry("x", x1, y0, y1, 0, 34, 12, 50)
    for a, b in ((-300, -190), (-150, 40), (80, 270), (310, 440)): p.lattice("y", y1, a, b, 74, 196, 10 if b - a > 120 else 6, 5, 2, 2 if b - a > 120 else 1)
    for a, b in ((-290, -120), (-70, 100), (150, 320)): p.lattice("y", y1, a, b, f + 62, f + 176, 8, 4, 2 if a != -70 else 1, 2)
    for i in range(6):
        c = y0 + 105 + i * 208; p.lattice("x", x1, c - 78, c + 78, f + 50, f + 182, 10, 5, (2, 1, 2, 0, 2, 2)[i], 2)
        if i != 4: p.lattice("x", x1, c - 78, c + 78, 60, 202, 10, 5, (2, 2, 0, 2, 2, 2)[i], 2)
    c = y0 + 105 + 4 * 208; p.entrance("x", x1, c - 84, c + 84, 190, 2); p.skirt("x", x1, y0 - 30, y1 + 66, f + 6, 82, 40); p.skirt("y", y1, x0 - 30, x1 + 66, f + 6, 72, 36)
    for q in (-300, -100, 100, 300, 462): p.on_y(y1, q - 5, q + 5, f + 6, h, "beam", None)
    for q in np.arange(y0, y1, 208): p.on_x(x1, q - 5, q + 5, f + 6, h, "beam_d", None)
    p.on_y(y1, x0, x1, h - 16, h, "beam", "pen"); p.on_x(x1, y0, y1, h - 16, h, "beam_d", "pen"); p.hip_roof(x0, x1, y0, y1, h, 230, "tile", 70)
    for i in range(3): p.lantern(x1 + 92, c - 90 + i * 90, 196, .95, "o" if i != 1 else "r")
    p.glow((x1 + 150, c, 0), (210, 150, 90), "w")


def wing(p, closed):
    """The wing with the rooms: its ground floor, and above it the upper floor, open or with its roof on."""
    f = FLOOR - SLAB; p.shade(0, FRONT, 0, LONG, 300)
    # the veranda below the corridor, up to where the baths begin
    x0 = 438; p.on_z(44, x0, FRONT - 6, 0, BATH[2], "plank_l"); [p.lines([(x, 0, 44), (x, BATH[2], 44)], "plank_j") for x in np.arange(x0 + 18, FRONT - 8, 18)]
    for i in range(5): a = 14 + i * 172; p.lattice("x", x0, a, a + 160, 46, 214, 10, 6, (2, 2, 1, 2, 2)[i], 2)
    p.box(x0, FRONT - 6, 0, BATH[2], 30, 44, None, "beam_l", "beam_l"); p.on_x(FRONT - 10, 0, BATH[2], 0, 30, "beam_d"); p.change([(x0, 0, 44), (FRONT - 6, 0, 44), (FRONT - 6, BATH[2], 44), (x0, BATH[2], 44)], "w1")
    for i in range(6): a = 6 + i * 172; p.box(FRONT - 18, FRONT - 6, a, a + 12, 44, f, None, "beam_l", "beam")
    p.on_y(LONG + 48, 0, FRONT, 0, f, "plaster", "pen"); p.on_x(FRONT, BATH[2], LONG + 49, 0, f, "plaster_d", "pen"); p.masonry("y", LONG + 48, 0, FRONT, 0, 30, 21, 50); p.lattice("y", LONG + 48, 60, 190, 90, 196, 6, 4, 1, 2); p.lattice("y", LONG + 48, 300, 470, 90, 196, 8, 4, 2, 2); p.on_y(LONG + 48, 0, FRONT, f - 14, f, "beam", "pen")
    if closed: upper(p); return
    # the floor above, cut open: planks of the corridor, mats of the rooms, where the walls stand
    p.box(0, FRONT, 0, LONG, f - 12, f, "plank", "beam_l", "beam"); p.on_z(f, DEEP, FRONT, 0, LONG, "plank"); [p.lines([(x, 0, f), (x, LONG, f)], "plank_j") for x in np.arange(DEEP + 21, FRONT, 21)]; rs = np.random.RandomState(22)
    for i in range(7):
        for a in np.arange(rs.uniform(0, 160), LONG, 210): x = DEEP + i * 21; p.lines([(x, a, f), (x + 21, a, f)], "plank_j")
    for i in range(4): room(p, i * ROOM, f)
    p.lines([(0, 0, f), (0, LONG, f), (FRONT, LONG, f), (FRONT, 0, f), (0, 0, f)], "pen")


def room(p, y, f):
    """One of the dark rooms next to those the game shows: mats, and the foot of its walls."""
    y1 = min(LONG, y + 365); p.on_z(f, 0, 72, y, y1, "plank_l"); m = 86; p.on_z(f, m, DEEP - 8, y + 24, y1 - 6, "mat"); w, d = (DEEP - 8 - m) / 2, (y1 - y - 30) / 2
    for (a, b, c, e) in ((0, 1, 0, .5), (0, 1, .5, 1), (1, 1.5, 0, 1), (1.5, 2, 0, 1), (0, .5, 1, 2), (.5, 1, 1, 2), (1, 2, 1, 1.5), (1, 2, 1.5, 2)):
        X0, X1, Y0, Y1 = m + a * w, m + b * w, y + 24 + c * d, y + 24 + e * d; along = X1 - X0 > Y1 - Y0; p.on_z(f, X0, X1, Y0, Y1, "mat_l" if (a + c) % 1 else "mat", "mat_e")
        for q in ((Y0, Y0 + 5), (Y1 - 5, Y1)) if along else (): p.on_z(f, X0, X1, *q, "mat_e")
        for q in () if along else ((X0, X0 + 5), (X1 - 5, X1)): p.on_z(f, *q, Y0, Y1, "mat_e")
    for a0, a1, b0, b1 in ((0, DEEP, y, y + 22), (0, 12, y, y1), (72, 84, y + 22, y1), (DEEP - 8, DEEP + 4, y, y1)): p.box(a0, a1, b0, b1, f, f + 7, "stub_l", "stub", "stub")
    if y1 + 30 < LONG: p.on_z(f, 0, DEEP, y1, y + ROOM, "stub")


def upper(p):
    """The upper floor with its walls, windows and roof."""
    f = FLOOR - SLAB; h = FLOOR + 214; p.on_x(FRONT, 0, LONG, f, h, "plaster_d", "pen"); p.on_y(LONG, 0, FRONT, f, h, "plaster", "pen"); p.on_x(FRONT, 0, LONG, f, f + 52, "beam", "pen"); [p.lines([(FRONT, a, f), (FRONT, a, f + 52)], "beam_d") for a in np.arange(16, LONG, 16)]; n = 10; w = LONG / n
    for i in range(n): a = i * w; p.lattice("x", FRONT, a + 14, a + w - 8, f + 60, h - 34, 12, 5, 2 if i not in (3, 8) else 1, 2); p.box(FRONT, FRONT + 7, a - 1, a + 9, f, h, None, "beam_l", "beam_d")
    p.lattice("y", LONG, 60, 200, f + 64, f + 170, 6, 4, 2, 2); p.lattice("y", LONG, 300, 440, f + 64, f + 170, 6, 4, 1, 2); p.on_y(LONG, 0, FRONT, f, f + 12, "beam", "pen"); p.on_y(LONG, 0, FRONT, h - 14, h, "beam", "pen"); p.on_x(FRONT, 0, LONG, h - 14, h, "beam_d", "pen")
    p.gable_roof(0, FRONT, 0, LONG, h, 185, "tile", "plaster", "y", 66, 0, 46)


def terrace(p):
    """The ground around the house: gravel, moss, stones, a pond."""
    p.on_z(0, 0, EDGE_X, -5200, EDGE_Y, "gravel"); rs = np.random.RandomState(31)
    p.on_z(0, FRONT, EDGE_X, BATH[3] + 4, EDGE_Y, "moss_m"); p.on_z(0, 0, FRONT, LONG + 48, EDGE_Y, "moss_m"); p.on_z(0, BATH[1], EDGE_X, 0, EDGE_Y, "moss_m"); p.on_z(0, 0, 551, -470, 0, "gravel")
    p.sown([(0, -900), (EDGE_X, 870)], "gravel_l", 1500, 32, (9, 3), only=("gravel",)); p.sown([(0, -900), (EDGE_X, 870)], "gravel_d", 1300, 33, (8, 3), only=("gravel",))


def bath(p):
    """The baths as one sees them from the house: the game draws its own over them."""
    x0, x1, y0, y1 = BATH; m = 1368.0; p.on_z(0, x0, x1, y0, y1, "terrace"); p.on_x(x1, y0, y1, -SLAB, 0, "wall_sd_d", "pen"); p.on_y(y1, x0, x1, -SLAB, 0, "wall_s", "pen"); rs = np.random.RandomState(41)
    for x in np.arange(x0, x1, 46):
        for y in np.arange(y0 + (int((x - x0) / 46) % 2) * 24, y1, 52): a, b = x + rs.uniform(0, 8), y + rs.uniform(0, 8); w, d = rs.uniform(30, 40), rs.uniform(34, 46); p.face([(a, b, 0), (min(x1, a + w), b + rs.uniform(-5, 5), 0), (min(x1, a + w + rs.uniform(-4, 4)), min(y1, b + d), 0), (a + rs.uniform(-4, 4), min(y1, b + d), 0)], "terrace_l" if rs.rand() < .5 else "gravel", "terrace_j")
    # the wall with its doors
    p.on_x(x0, y0, y1, 0, 236, "plaster_d", "pen")
    for i in range(8):
        a = y0 + 14 + i * 122
        if i in (1, 6): p.entrance("x", x0, a, a + 108, 178, 2)
        else: p.lattice("x", x0, a, a + 108, 4, 180, 8, 6, 2, 1)
    for a in (y0, m - 9, y1 - 18): p.box(x0, x0 + 18, a, a + 18, 0, 240, None, "beam_l", "beam")
    for a, b in ((y0 + 90, m - 40), (m + 90, y1 - 60)):
        c, d = x0 + 178, x1 - 74; p.box(c - 20, d + 20, a - 20, b + 20, 0, 12, "beam_l", "beam_l", "beam"); p.on_z(6, c, d, a, b, "hot", "pen"); p.on_z(6, c, c + 16, a, b, "hot_e"); p.on_z(6, c, d, a, a + 16, "hot_e")
        for tone, n, s in (("hot_l", 60, 30), ("hot_d", 50, 26)):
            for u, v in zip(rs.uniform(c + 30, d - 30, n), rs.uniform(a + 30, b - 30, n)): X, Y = p.at(u, v, 6); r = s * rs.uniform(.5, 1.5) * p.k; p.fill2([(X - r, Y), (X - r * .5, Y - 2.4 * p.k), (X + r, Y - 1 * p.k), (X + r * .5, Y + 2.4 * p.k)], tone)
    for x, y, w, h, s in ((x0 + 150, m - 60, 70, 34, 1), (x1 - 90, y0 + 60, 78, 40, 2), (x1 - 50, m - 70, 66, 34, 3), (x0 + 160, y1 - 70, 70, 36, 4), (x1 - 60, y1 - 90, 74, 40, 5), (x1 - 160, y1 - 40, 60, 28, 6)): p.rock(x, y, 0, w, h, s)
    for x in (x0 + 200, x0 + 400, x0 + 580): p.lantern_stone(x, y1 - 30)
    # cloths between the two halves and at the far end
    for y in (y0 + 8, m):
        p.box(x1 - 24, x1 - 6, y - 9, y + 9, 0, 236, "beam_l", "beam_l", "beam"); p.band((x0 + 18, y, 222), (x1 - 15, y, 222), 3, "beam")
        for i in range(4): a = x0 + 34 + i * 138; p.on_y(y, a, a + 122, 26, 218, "cloth_w", "pen"); p.on_y(y, a + 74, a + 122, 26, 218, "cloth_wd")


def river(p):
    """The river below the terrace; it comes from the left, turns around the corner with the baths and runs off to the right."""
    w = WATER; p.on_z(w, -5200, 5200, EDGE_Y, 6200, "river"); p.on_z(w, EDGE_X, 5200, -5200, 6200, "river"); d = -w * 2.36 / 1.93
    p.on_z(w, -5200, EDGE_X + d * .5, EDGE_Y, EDGE_Y + d * .62, "river_d"); p.on_z(w, EDGE_X, EDGE_X + d * .62, -5200, EDGE_Y + d * .5, "river_d"); rs = np.random.RandomState(51); k = p.k
    def dash(X, Y, half, tone, h=2.2, lean=0.0): p.fill2([(X - half * k, Y - (h * .4 + half * lean) * k), (X - half * .6 * k, Y - (h + half * lean * .6) * k), (X + half * .7 * k, Y - (h - half * lean * .7) * k), (X + half * k, Y - (h * .2 - half * lean) * k), (X + half * .5 * k, Y + (h + half * lean * .5) * k), (X - half * .5 * k, Y + (h - half * lean * .5) * k)], tone)
    for tone, n, size in (("river_l", 2600, 38), ("river_d", 900, 30), ("river_m", 700, 24)):
        x, y = rs.uniform(-2300, 3600, n), rs.uniform(-3200, 4600, n)
        for a, b in zip(x, y):
            if (a > EDGE_X + 30 or b > EDGE_Y + 30) and a < BANK and b < BANK + 900: X, Y = p.at(a, b, w); front = b > EDGE_Y + (a - EDGE_X) if a > EDGE_X else True; dash(X, Y, size * rs.uniform(.5, 1.6), tone, 2.4, .5 if front else -.5)
    p.masonry("x", EDGE_X, -5200, EDGE_Y, w, 0, 52, 74); p.masonry("y", EDGE_Y, -5200, EDGE_X, w, 0, 53, 74); p.on_x(EDGE_X, -5200, EDGE_Y, w, w + 14, "moss_d"); p.on_y(EDGE_Y, -5200, EDGE_X, w, w + 14, "moss_d")
    return dash


def bridge(p, y0, y1):
    """The red bridge: an arch over the river."""
    a, b = EDGE_X - 20, BANK + 20; n = 22; X = np.linspace(a, b, n + 1); Z = 6 + 74 * np.sin(np.pi * (X - a) / (b - a)); w = WATER
    p.change([(a, y0 + 40, w), (b, y0 + 40, w), (b, y1 + 40, w), (a, y1 + 40, w)], "s2")
    for i in range(1, 4): x = a + (b - a) * i / 4; [p.box(x - 9, x + 9, q - 9, q + 9, w, 6 + 74 * np.sin(np.pi * i / 4) - 10, None, "rail_rd", "rail_rd") for q in (y0 + 14, y1 - 14)]
    def rail(y):
        for i in range(0, n + 1, 2): p.box(X[i] - 5, X[i] + 5, y - 5, y + 5, Z[i], Z[i] + 78, "iron_l", "rail_r", "rail_rd"); p.box(X[i] - 6, X[i] + 6, y - 6, y + 6, Z[i] + 78, Z[i] + 88, "iron_l", "iron", "iron_d")
        for up, th in ((34, 4), (62, 6)): p.face([(x, y, z + up + th) for x, z in zip(X, Z)] + [(x, y, z + up) for x, z in zip(X[::-1], Z[::-1])], "rail_r"); p.lines([(x, y, z + up + th) for x, z in zip(X, Z)], "rail_rl"); p.lines([(x, y, z + up) for x, z in zip(X, Z)], "pen")
    rail(y0)
    for i in range(n): p.face([(X[i], y0, Z[i]), (X[i + 1], y0, Z[i + 1]), (X[i + 1], y1, Z[i + 1]), (X[i], y1, Z[i])], "wood_l" if i % 2 else "beam_l", "beam")
    p.face([(x, y1, z) for x, z in zip(X, Z)] + [(x, y1, z - 22) for x, z in zip(X[::-1], Z[::-1])], "rail_r", "pen"); rail(y1)


def bank(p):
    """The other bank of the river."""
    z = -30; p.on_x(BANK, -5200, 5200, WATER, z, "wall_sd", "pen"); p.on_z(z, BANK, 5200, -5200, BANK + 900, "moss_m"); p.on_z(z, -5200, 5200, BANK + 900, 6200, "moss_m"); p.on_z(z, BANK, BANK + 60, -5200, BANK + 900, "terrace", "terrace_j")


def draw(box, k, t=None, closed=False):
    t = t or tones(); p = Inn(t, box, k, "wood_soil"); hill(p); main_house(p); terrace(p); river(p); bath(p); wing(p, closed); bridge(p, 330, 500); bank(p); return p


if __name__ == "__main__":
    import sys, time
    from PIL import Image
    a = time.time(); box = [float(v) for v in sys.argv[2:6]]; k = float(sys.argv[6]); closed = len(sys.argv) > 7 and sys.argv[7] == "bath"; t = tones(); up = FLOOR * 2.36; p = draw([box[0], box[1] - up, box[2], box[3] - up], k, t, closed); Image.fromarray(np.clip(t.colours(0)[p.px] + .5, 0, 255).astype(np.uint8)).save(sys.argv[1]); print(p.px.shape, len(t.table), "materials", round(time.time() - a, 1), "s")
