import sys
sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
F='art/inn.py'
# tones: maples, steam
sub(F,'''    for n, c in (("hot", "3f8f8c"),''','''    for n, c in (("maple_a", "a5483f"), ("maple_b", "82383a"), ("maple_c", "602d35"), ("maple_d", "44242f"), ("maple_p", "311d28"), ("koi", "d8743f"), ("koi_w", "d6cfc4"), ("pad", "3f6b4c")): A(n, c)
    for n, c in (("hot", "3f8f8c"),''')
sub(F,'''    return t


class Inn(Quarter):''','''    t.LIGHT = dict(t.LIGHT, v1=(.95, (13, 15, 18), 1), v2=(.90, (30, 34, 40), 1), v3=(.84, (50, 56, 64), 1)); return t   # v: steam


class Inn(Quarter):''')
sub(F,'''    def lantern_stone(self, x, y, z=0.0, on=2): market.stone_lantern(self, x, y, z, on)
''','''    def lantern_stone(self, x, y, z=0.0, on=2): market.stone_lantern(self, x, y, z, on)

    def maple(self, x, y, z, h, w, seed): self.lowered(z, self.tree, x, y, h, w, ("maple_a", "maple_b", "maple_c", "maple_d"), "maple_p", seed, leaf=8.0, specks=.05, stem=.05)
    def bush(self, x, y, z, h, w, seed, kind="leaf"): self.lowered(z, self.shrub, x, y, h, w, tuple(f"{kind}_{q}" for q in "abcd"), kind + "_p", seed)

    def pines(self, x, y, z, h, w, seed):
        """A garden pine: a bent trunk that carries flat cushions of needles."""
        X, Y = self.at(x, y, z)
        if X + w * 2 * self.k < 0 or X - w * 2 * self.k > self.w or Y < 0 or Y - h * 3 * self.k > self.h: return
        rs = np.random.RandomState(seed); k = self.k; H, W = h * 2.36, w * 1.93; self.change(self.ring((x, y, z), w * .42, squash=1), "s1"); pts = [(0, 0), (W * .07, H * .22), (-W * .05, H * .45), (W * .06, H * .68), (0, H * .88)]
        for (a, b), (c, d), th in zip(pts, pts[1:], (15, 12, 9, 6)): self.fill2([(X + (a - th * .5) * k, Y - b * k), (X + (a + th * .5) * k, Y - b * k), (X + (c + th * .4) * k, Y - d * k), (X + (c - th * .4) * k, Y - d * k)], "bark"); self.fill2([(X + (a + th * .1) * k, Y - b * k), (X + (a + th * .5) * k, Y - b * k), (X + (c + th * .4) * k, Y - d * k), (X + (c + th * .1) * k, Y - d * k)], "bark_d"); [self.line2((X + (a + s * th * .5) * k, Y - b * k), (X + (c + s * th * .4) * k, Y - d * k), "pen") for s in (-1, 1)]
        for cx, up, r in ((-.30, .40, .30), (.31, .52, .27), (-.24, .66, .25), (.20, .80, .24), (-.02, .95, .27)):
            cl = [(cx * W + q * r * W, up * H + rs.uniform(-3, 3) + (1 - abs(q)) * H * .045, H * .055 + r * W * .10) for q in (-.72, -.36, 0, .36, .72)]; a, foot = self.leafy(cl, ("pine_a", "pine_b", "pine_c", "pine_d"), "pine_p", seed + int(up * 100), 6.5, specks=.03); X0, Y0 = int(round(X - foot[0])), int(round(Y - foot[1])); x0, y0 = max(0, X0), max(0, Y0); x1, y1 = min(self.w, X0 + a.shape[1]), min(self.h, Y0 + a.shape[0])
            if x1 > x0 and y1 > y0: q = a[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]; m = q > 0; self.px[y0:y1, x0:x1][m] = q[m]

    def steam(self, x, y, z, h, w, seed):
        """Steam above hot water: a few wisps that rise and bend, paler where they lie on each other."""
        rs = np.random.RandomState(seed); X, Y = self.at(x, y, z); k = self.k
        for i in range(5):
            a = X + rs.uniform(-.5, .5) * w * 1.93 * k; H = h * 2.36 * k * rs.uniform(.6, 1.1); b = w * 1.93 * k * rs.uniform(.09, .17); s = rs.uniform(0, 6); t = np.linspace(0, 1, 15); c = a + np.sin(t * 5.5 + s) * b * (.4 + t); r = b * np.sin(np.pi * np.clip(t * .92 + .06, 0, 1)) ** .7; L = [(p - q, Y - u * H) for p, q, u in zip(c, r, t)]; R = [(p + q, Y - u * H) for p, q, u in zip(c, r, t)]; self.change(L + R[::-1], f"v{1 + i % 2}", True)
''')
# the order: ground first, then the main house; the wing before the baths
sub(F,'hill(p); main_house(p); terrace(p); river(p); bath(p); wing(p, closed); bridge(p, 330, 500); bank(p); return p','terrace(p); hill(p); main_house(p); river(p); garden_behind(p); wing(p, closed); bath(p); garden(p); bridge(p, 330, 500); bank(p); return p')
sub(F,'''p.on_x(FRONT, BATH[2], LONG + 49, 0, f, "plaster_d", "pen"); ''','')
# hill: its ground only behind the house
sub(F,'''p.face([(-430, -5200, 0), (-430, 5200, 0), (x0, 5200, slope(x0)), (x0, -5200, slope(x0))], "wood_soil"); p.on_z(0, -430, 0, -5200, 5200, "moss_d");''','''p.face([(-430, -5200, 0), (-430, EDGE_Y, 0), (x0, EDGE_Y, slope(x0)), (x0, -5200, slope(x0))], "wood_soil"); p.on_z(0, -430, 0, -5200, EDGE_Y, "moss_d");''')
sub(F,'''for y in np.arange(-3300 + (i % 2) * 120, 4300, 245):''','''for y in np.arange(-3300 + (i % 2) * 120, EDGE_Y - 60, 245):''')
sub(F,'''    for s in steps[q:]: step(p, *s)
''','''    for s in steps[q:]: step(p, *s)
    p.torii(-420, 1170, 0)
''')
# the end wall reaches as far as the plan above it
sub(F,'''def upper(p):
    """The upper floor with its walls, windows and roof."""
    f = FLOOR - SLAB;''','''def upper(p):
    """The upper floor with its walls, windows and roof."""
    LONG = END; f = FLOOR - SLAB;''')
sub(F,'''ROOM = 456.5                                                      # from one room to the next''','''ROOM = 456.5; END = LONG + 48                                     # from one room to the next; where the house ends''')
s=open('/home/user/ntraholic-vita-port/port/'+F).read(); a=s.index('def wing(p, closed):'); b=s.index('def room(p, y, f):'); w=s[a:b]
w=w.replace('LONG + 48','END').replace('p.box(0, FRONT, 0, LONG, f - 12, f,','p.box(0, FRONT, 0, END, f - 12, f,').replace('p.on_z(f, DEEP, FRONT, 0, LONG, "plank")','p.on_z(f, DEEP, FRONT, 0, END, "plank")').replace('[p.lines([(x, 0, f), (x, LONG, f)], "plank_j")','[p.lines([(x, 0, f), (x, END, f)], "plank_j")').replace('np.arange(rs.uniform(0, 160), LONG, 210)','np.arange(rs.uniform(0, 160), END, 210)').replace('p.lines([(0, 0, f), (0, LONG, f), (FRONT, LONG, f), (FRONT, 0, f), (0, 0, f)], "pen")','p.box(0, FRONT, LONG - 14, END, f, f + 7, "stub_l", "stub", "stub"); p.lines([(0, 0, f), (0, END, f), (FRONT, END, f), (FRONT, 0, f), (0, 0, f)], "pen")')
s=s[:a]+w+s[b:]
# the baths: steam
s=s.replace('''    for x in (x0 + 200, x0 + 400, x0 + 580): p.lantern_stone(x, y1 - 30)
''','''    for x in (x0 + 200, x0 + 400, x0 + 580): p.lantern_stone(x, y1 - 30); p.glow((x, y1 - 30, 0), (96, 60), "w")
    for x, y, s in ((x0 + 330, y0 + 250, 1), (x0 + 430, y0 + 330, 2), (x0 + 330, m + 230, 3), (x0 + 440, m + 300, 4)): p.steam(x, y, 6, 150, 120, s)
''',1)
# gardens, the other bank
a=s.index('def bank(p):'); b=s.index('def draw(box, k, t=None, closed=False):')
s=s[:a]+'''def garden_behind(p):
    """Moss, stones and a fence between the rooms' windows and the wood."""
    p.sown([(-420, -400), (0, 1950)], "moss_l", 420, 61, (12, 4), only=("moss_d",)); p.bamboo("x", -262, 40, 1040, 170); p.bamboo("x", -262, 1290, END + 40, 170); p.on_z(0, -430, 0, 1090, 1250, "terrace"); p.slabs(-430, 0, 1094, 1246, 70, 76, "terrace", "terrace_j", 0, .5)
    for x, y, w, h, s in ((-190, 180, 90, 46, 1), (-150, 250, 56, 26, 2), (-120, 760, 84, 40, 3), (-210, 1420, 100, 52, 4), (-160, 1490, 60, 30, 5)): p.rock(x, y, 0, w, h, s)
    p.lantern_stone(-120, 480); p.lantern_stone(-130, 1330); p.pines(-150, 620, 0, 210, 190, 62); p.bush(-200, 330, 0, 60, 110, 63); p.bush(-180, 900, 0, 56, 120, 64); p.pines(-170, 1650, 0, 200, 180, 65); p.bush(-90, 1560, 0, 50, 96, 66)


def garden(p):
    """In front of the wing and the main house: a pond, a path of stones from the bridge, trees."""
    rs = np.random.RandomState(71)
    # paths: from the bridge to the wing, then to the door of the main house
    p.on_z(0, 690, EDGE_X, 345, 485, "terrace"); p.slabs(690, EDGE_X, 345, 485, 72, 70, "terrace", "terrace_j", 0, .5); p.on_z(0, 690, 830, -850, 345, "terrace"); p.slabs(690, 830, -850, 345, 70, 72, "terrace", "terrace_j", 0, .5); p.slabs(552, 690, -850, -716, 69, 67, "terrace", "terrace_j", 0, .5); p.slabs(560, 690, 380, 450, 65, 70, "terrace", "terrace_j", 0, 0); p.box(556, 612, 372, 458, 0, 20, "stone_l", "stone", "stone_d")
    for q in ((690, 345, EDGE_X, 345), (690, 485, EDGE_X, 485), (690, 485, 690, 345), (830, 345, 830, -850), (690, 345, 690, -716)): p.lines([(q[0], q[1], 0), (q[2], q[3], 0)], "terrace_j")
    # the light of the veranda and of the door on the ground
    for i in (0, 1, 3, 4): a = 20 + i * 172; p.change([(556, a, 0), (556, a + 150, 0), (650, a + 176, 0), (650, a + 26, 0)], "w1")
    # the pond: an outline of stones, water, koi, leaves
    c = (985, 20); n = 22; a = np.linspace(0, 2 * np.pi, n, endpoint=False); r = 1 + .16 * np.sin(2 * a + .8) + .09 * np.sin(3 * a); ring = lambda k, z: [(c[0] + np.cos(t) * 128 * q * k, c[1] + np.sin(t) * 235 * q * k, z) for t, q in zip(a, r)]
    p.face(ring(1.10, 0), "moss_l"); p.face(ring(1.0, 0), "river_e", "pen"); p.face([(x, y, -14) for x, y, _ in ring(.97, 0)], "river"); p.face([(x, y, -14) for x, y, _ in ring(.80, 0)], "river_l")
    for _ in range(26): x, y = c[0] + rs.uniform(-.6, .6) * 120, c[1] + rs.uniform(-.7, .7) * 220; X, Y = p.at(x, y, -14); q = rs.uniform(12, 32) * p.k; p.fill2([(X - q, Y), (X, Y - 1.8 * p.k), (X + q, Y), (X, Y + 1.8 * p.k)], "river_m")
    for x, y, w, t in ((960, -70, 1, "koi"), (1010, 40, -1, "koi_w"), (950, 110, 1, "koi"), (1030, -40, -1, "koi")): X, Y = p.at(x, y, -14); k = p.k; p.fill2([(X - 17 * k * w, Y + 6 * k), (X - 4 * k, Y - 4 * k), (X + 13 * k * w, Y - 8 * k), (X + 17 * k * w, Y - 6 * k), (X + 4 * k, Y + 5 * k)], t); p.fill2([(X - 17 * k * w, Y + 6 * k), (X - 26 * k * w, Y + 5 * k), (X - 22 * k * w, Y + 13 * k)], t)
    for x, y, q in ((1040, 120, 17), (1062, 96, 12), (925, -120, 15), (950, -146, 11), (1020, 170, 12)): p.face(p.ring((x, y, -13), q), "pad", "pen_f")
    order = sorted(ring(1.05, 0), key=lambda v: v[0] + v[1])
    for i, (x, y, _) in enumerate(order): p.rock(x, y, 0, rs.uniform(38, 74), rs.uniform(16, 34), 100 + i)
    p.pines(880, -220, 0, 250, 230, 72); p.lantern_stone(890, 215); p.glow((890, 215, 0), (90, 56), "w")
    # raked gravel around the pond
    for k in (1.32, 1.42, 1.52): q = ring(k, 0); [p.lines([u, v], "gravel_d") for u, v in zip(q, q[1:] + q[:1]) if 836 < min(u[0], v[0]) and max(u[0], v[0]) < 1190 and max(u[1], v[1]) < 338]
    # trees and stones
    p.maple(1150, -300, 0, 330, 300, 73); p.bush(1160, 250, 0, 58, 110, 74); p.bush(1110, 300, 0, 44, 84, 75); p.rock(1196, 180, 0, 80, 44, 76)
    for x, y, s in ((640, -660, 81), (640, -920, 82)): p.bush(x, y, 0, 66, 110, s)
    p.lantern_stone(870, -600); p.lantern_stone(870, -960); p.lantern_stone(1200, 310); p.lantern_stone(1200, 520); [p.glow((x, y, 0), (96, 60), "w") for x, y in ((870, -600), (870, -960), (1200, 310), (1200, 520))]
    p.bamboo("x", 1236, -2600, 316, 96); p.maple(860, 640, 0, 340, 300, 77); p.bush(1120, 600, 0, 60, 120, 78); p.rock(1010, 590, 0, 84, 40, 79); p.bush(1040, 740, 0, 52, 100, 80); p.bamboo("x", 1236, 514, 862, 96)
    # low things around the baths
    rs = np.random.RandomState(83)
    for y in np.arange(910, 1900, 96): p.rock(1216 + rs.uniform(-10, 10), y + rs.uniform(-20, 20), 0, rs.uniform(36, 60), rs.uniform(14, 24), int(y))
    for x in np.arange(610, 1240, 104): p.rock(x + rs.uniform(-20, 20), 1916 + rs.uniform(-10, 10), 0, rs.uniform(40, 66), rs.uniform(14, 24), int(x))


def bank(p):
    """The other bank of the river: a wall, a path with lamps, the roofs of the village, trees."""
    z = -30; Y = BANK + 940; rs = np.random.RandomState(91); p.masonry("x", 5200, 0, 1, z - 1, z, 1) if False else None
    p.on_z(z, BANK, 5200, -5200, Y, "moss_m"); p.on_z(z, -5200, 5200, Y, 6200, "moss_m"); p.sown([(BANK + 200, -900), (4000, Y)], "moss_l", 900, 92, (14, 4), z, only=("moss_m",)); p.sown([(-2500, Y), (2000, Y + 1500)], "moss_l", 700, 93, (14, 4), z, only=("moss_m",))
    p.on_z(z, BANK, BANK + 200, -5200, Y, "walk"); p.slabs(BANK + 24, BANK + 200, -1500, Y, 60, 60, "walk", "walk_j", z, .5); p.on_z(z, BANK, BANK + 24, -5200, Y, "stone_l", "pen"); [p.lines([(BANK, y, z), (BANK + 24, y, z)], "stone_j") for y in range(-1500, int(Y), 80)]
    p.on_z(z, BANK + 200, 5200, 330, 500, "walk"); p.slabs(BANK + 200, 3400, 330, 500, 60, 58, "walk", "walk_j", z, .5)
    for a, b in ((-1500, 310), (520, int(Y))): p.rail([(BANK + 12, y, z) for y in range(a, b, 125)] + [(BANK + 12, b, z)], 70, 16, "iron_l", "iron")
    for y in (-420, 230, 620, 1330, 2040): p.lamp(BANK + 150, y, 270, z)
    p.maple(BANK + 300, 640, z, 330, 300, 94)
    p.lowered(z, p.house, 2420, 2800, -420, 60, 290, "grey", "roof", "y", None, 95); p.lowered(z, p.house, 2440, 2860, 760, 1180, 300, "sand", "roof2", "x", None, 96); p.lowered(z, p.house, 2440, 2820, 1440, 1840, 290, "slate", "roof3", "y", None, 97)
    p.bush(BANK + 280, 1300, z, 70, 130, 98); p.maple(BANK + 290, 1980, z, 320, 290, 99)
    for x, s in ((-1700, 1), (-1250, 2), (-800, 3), (-330, 4), (150, 5), (640, 6), (1150, 7)):
        if s % 3 == 0: p.maple(x, Y + 150, z, 320, 300, 100 + s)
        else: p.cedar(x, Y + 170, z, 620, 280, 100 + s)
    for x in (-1500, -560, 390, 900): p.bush(x, Y + 70, z, 70, 140, int(x) + 2000)


'''+s[b:]
# mirrored lights
s=s.replace('''    p.masonry("x", EDGE_X, -5200, EDGE_Y, w, 0, 52, 74);''','''    def mirrored(x, y, z0, z1, half, tones=("mir_a", "mir_b", "mir_c")):
        """The image of a lit thing hangs upside down below the water, broken by the waves."""
        n = max(4, int((z1 - z0) / 7)); r = np.random.RandomState(int(x * 7 + y))
        for i in range(n):
            f = (i + .5) / n; a, b = p.at(x, y, 2 * w - (z0 + (z1 - z0) * f)); e = 1 - abs(2 * f - 1); dash(a + r.uniform(-7, 7) * k, b, half * r.uniform(.55, 1.15) * (.55 + .45 * e), tones[0] if e > .55 and r.rand() < .7 else tones[1] if e > .2 or r.rand() < .5 else tones[2], 2.4)
    for a0, a1, b0, b1 in ((60, 190, 90, 196), (300, 470, 90, 196), (60, 200, 318, 424), (300, 440, 318, 424)):
        for u in np.arange(a0 + 16, a1, 34): mirrored(u, END, b0, b1, 26, ("mir_a", "mir_b", "mir_c") if a0 < 300 or b0 < 200 else ("mir_b", "mir_b", "mir_c"))
    for x in (751, 951, 1131): mirrored(x, 1836, 70, 94, 15)
    p.masonry("x", EDGE_X, -5200, EDGE_Y, w, 0, 52, 74);''',1)
open('/home/user/ntraholic-vita-port/port/'+F,'w').write(s)
