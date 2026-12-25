f='/home/user/ntraholic-vita-port/port/art/market.py'; s=open(f).read()
a=s.index('# ---- the parts of the quarter, from far to near'); b=s.index('if __name__ == "__main__":')
new='''# ---- the parts of the quarter, from far to near
def behind(p):
    """The houses behind the market. Between them run narrow lanes."""
    p.on_z(0, -1700, LONG, -2600, 640, "back"); p.sown([(-1200, -2000), (LONG, 0)], "back_l", 900, 3, (18, 4), only=("back",)); p.sown([(-1200, -2000), (LONG, 0)], "back_d", 700, 4, (14, 4), only=("back",))
    for y0, y1 in ((-172, -22), (-760, -620), (-1340, -1200)): p.on_z(0, -1700, LONG, y0, y1, "road"); p.sown([(-1200, y0), (LONG, y1)], "road_l", 160, 5, (15, 3), only=("road",)); p.lines([(-1700, y1, 0), (LONG, y1, 0)], "back_l"); p.lines([(-1700, y0, 0), (LONG, y0, 0)], "back_d")
    p.haze = .62
    p.house(-60, 300, -1760, -1390, 310, "mauve", "roof2", "y", seed=21); p.block(380, 720, -1770, -1390, 600, "slate", 22, 3); p.house(800, 1180, -1760, -1400, 310, "grey", "roof3", "x", seed=23)
    p.haze = .48
    p.house(-330, 50, -1160, -800, 310, "slate", "roof2", "x", seed=31); p.block(130, 480, -1170, -790, 560, "dark", 32, 3); p.house(560, 900, -1160, -800, 320, "sand", "roof3", "y", seed=33); p.pole(955, -780, 620); p.house(1010, 1380, -1150, -790, 300, "grey", "roof", "x", seed=34); p.block(1460, 1800, -1160, -800, 420, "mauve", 35, 2)
    p.haze = .34
    p.house(-420, -60, -580, -220, 310, "mauve", "roof", "y", seed=41); p.house(40, 400, -580, -210, 320, "grey", "roof2", "x", seed=42); p.pole(446, -196, 600)
    p.house(500, 820, -580, -220, 310, "sage", "roof3", "y", seed=43); p.shrub(862, -240, 80, 80, ("leaf_a", "leaf_b", "leaf_c", "leaf_d"), seed=45); p.house(900, 1270, -570, -220, 300, "slate", "roof", "x", seed=44); p.cooler(930, -214)
    p.haze = .26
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
    [p.on_z(z, 2090 + i * 82, 2090 + i * 82 + 44, 636, 946, "line") for i in range(5)]; [p.on_z(z, x0, x1, y, y + 16, "line_d") for x0, x1, y in ((2076, 2266, 560), (2268, 2452, 1004))]
    p.sown([(2080, 620), (2460, 960)], "road_l", 46, 83, (10, 3), z, only=("line",))
    p.face(p.ring((2200, 380, z), 31), "walk_j", "pen_f"); p.face(p.ring((2200, 380, z), 23), "road_d", "pen_f"); p.face(p.ring((1962, 210, z), 27), "road_d", "pen_f"); p.on_z(z, 2060, 2078, 1100, 1160, "iron_d", "kerb_j")
    # the pink of the gate's letters on the paving, the lamps at the crossing
    p.glow((1975, 782, z), (215, 132), "p", squash=1.15)
    p.lamp(2526, 590, 300, z, -1); p.lamp(2020, 1190, 128 + 40, z, 1) if False else None
    p.tree_low(2640, 340, z, 330, 300, 84); p.tree_low(2640, 960, z, 330, 300, 85); p.hedge_low(2700, 2760, -300, 2300, 70, z, 86); p.bench(2600, 610, z)
    p.van_low(2330, 90, z, 300, 128); p.bicycle_low(2004, 180, z, "red"); p.bicycle_low(2004, 306, z, "blue_l")


def canal(p):
    """The wall under the market's edge, the water and what mirrors itself in it."""
    x0, x1 = -1700, 2046; w = WATER; yb = BANK; p.on_z(w, x0, 3300, WIDE, yb + 60, "water")
    # the wall
    p.on_y(WIDE, x0, 0, w, 0, "stone", "pen"); p.blocks("y", WIDE, x0, x1, w, LOW, 27, 78, "stone"); p.blocks("y", WIDE, x0, 0, LOW, 0, 31, 90, "stone"); p.on_y(WIDE, x0, x1, w, w + 16, "moss"); p.sown_wall(WIDE, x0, x1, w + 14, w + 30, "moss", 420, 101); p.on_y(WIDE, x0, x1, LOW - 9, LOW, "stone_d")
    for x in (330, 1060, 1640): p.face(p.ring((x, WIDE, w + 52), 19, "y"), "stone_j", "pen"); p.face(p.ring((x, WIDE, w + 50), 14, "y"), "water_e")
    # its mirror image lies on the water as a dark band, further out the sky
    d = (LOW - w) * 2.36 / 1.93; p.on_z(w, x0, 3300, WIDE, WIDE + d, "water_d"); p.on_z(w, x0, 3300, WIDE, WIDE + 13, "water_e")
    rs = np.random.RandomState(102); k = p.k
    def dash(X, Y, half, tone, h=2.2): p.fill2([(X - half * k, Y - h * .4 * k), (X - half * .6 * k, Y - h * k), (X + half * .7 * k, Y - h * k), (X + half * k, Y - h * .2 * k), (X + half * .5 * k, Y + h * k), (X - half * .5 * k, Y + h * k)], tone)
    for tone, n, size in (("water_l", 900, 26), ("water_d", 420, 22), ("water_m", 170, 16)):
        for x, y in zip(rs.uniform(-900, 2300, n), rs.uniform(WIDE + d * (.96 if tone == "water_d" else 1.04), yb + 40, n)): X, Y = p.at(x, y, w); dash(X, Y, size * rs.uniform(.5, 1.5), tone)
    for x, y in zip(rs.uniform(-900, 2300, 190), rs.uniform(WIDE + 24, WIDE + d, 190)): X, Y = p.at(x, y, w); dash(X, Y, rs.uniform(10, 30), "water")
    # the lanterns of the five stands: every light hangs upside down below the water's surface, drawn out and broken by the waves
    for sx, sy in ((-13.27, 2.16), (-18.13, 4.58), (-28.19, 9.53), (-33.01, 12.19), (-38.05, 14.99)):
        X0, Y0 = (sx - AT[0]) / AT[2] - 368.5, (AT[1] - sy) / AT[2] - 510
        for r in range(3):
            for c in range(5):
                X, Y = X0 + 62 + c * 72.5, Y0 + 88 + c * 36.2 + r * 109; y = STAND; x = X / 1.93 + y; z = ((x + y) * .965 - Y) / 2.36; a, b = p.at(x, y, 2 * w - z); bright = (r + c * 2) % 3
                for i in range(-4, 5): f = 1 - abs(i) / 5.2; dash(a + rs.uniform(-7, 7) * k, b + i * 9.5 * k, (24 * f + 3) * rs.uniform(.7, 1.15), "mir_b" if abs(i) > 1 or bright == 2 else "mir_a", 2.6); dash(a + rs.uniform(-16, 16) * k, b + (i * 9.5 + 5) * k, rs.uniform(5, 13), "mir_c", 1.6)
    # the blue lamps between them
    for sx, sy in ((-34.48, 18.65), (-26.98, 14.92), (-19.75, 10.92), (-12.16, 7.18)):
        X, Y = (sx - AT[0]) / AT[2] + 30, (AT[1] - sy) / AT[2] - 270; y = 962; x = X / 1.93 + y; z = ((x + y) * .965 - Y) / 2.36; a, b = p.at(x, y, 2 * w - z)
        for i in range(-6, 7): dash(a + rs.uniform(-6, 6) * k, b + i * 10 * k, rs.uniform(5, 15) * (1 - abs(i) / 9), "mir_k" if abs(i) < 3 else "mir_n", 2.2)
    boat(p, 560, 1560, dash, rs)


STAND = 1165                                                      # how far down the street's side the lantern stands are


def boat(p, x, y, dash, rs):
    """A roofed boat at its mooring: a long low hull, paper windows with light behind them, lanterns along the eaves."""
    w = WATER; L, B = 560, 150; k = p.k; p.change([(x - 40, y + B, w), (x + L + 60, y + B, w), (x + L + 60, y + B + 34, w), (x - 20, y + B + 40, w)], "s2")
    hull = [(0, 34), (-46, 52), (-30, 6), (12, 0), (L - 10, 0), (L + 34, 8), (L + 62, 58), (L, 34)]                     # the outline of its side
    p.face([(x, y, w + 34), (x + L, y, w + 34), (x + L, y + B, w + 34), (x, y + B, w + 34)], "wood_l", "pen"); m = y + B / 2
    p.face([(x + L, y + 8, w + 34), (x + L + 62, m - 16, w + 58), (x + L + 62, m + 16, w + 58), (x + L, y + B - 8, w + 34)], "wood_l", "pen"); p.face([(x, y + 8, w + 34), (x - 46, m - 20, w + 52), (x - 46, m + 20, w + 52), (x, y + B - 8, w + 34)], "wood_l", "pen")
    p.face([(x - 46, m + 20, w + 52), (x, y + B, w + 34), (x + L, y + B, w + 34), (x + L + 62, m + 16, w + 58), (x + L + 34, m + 30, w + 8), (x + L - 10, y + B - 6, w), (x + 12, y + B - 6, w), (x - 30, m + 26, w + 6)], "wood_n", "pen"); p.face([(x + L + 62, m - 16, w + 58), (x + L + 62, m + 16, w + 58), (x + L + 34, m + 30, w + 8), (x + L + 34, m - 20, w + 8)], "wood_e", "pen")
    p.lines([(x - 40, m + 24, w + 40), (x, y + B, w + 24), (x + L, y + B, w + 24), (x + L + 54, m + 20, w + 44)], "gold_d")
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
    p.wire((x - 40, m, w + 52), (x - 120, WIDE, LOW - 14), 14, "gold_d")


def far_bank(p):
    """The other side of the canal: a promenade with willows."""
    z = LOW; y = BANK; p.on_z(z, -1700, 3300, y, 4200, "walk"); p.on_z(z, -1700, 3300, y, y + 30, "stone_l", "pen"); [p.lines([(x, y, z), (x, y + 30, z)], "stone_j") for x in range(-300, 2300, 88)]
    p.slabs(300, 1700, y + 30, y + 250, 54, 54, "walk", "walk_j", z, .5); p.on_z(z, -1700, 3300, y + 250, y + 262, "kerb"); p.on_z(z, -1700, 3300, y + 262, 4200, "grass"); a = [(500, y + 262), (1500, 2700)]; p.sown(a, "grass_l", 420, 111, (22, 5), z, only=("grass",)); p.sown(a, "grass_d", 260, 112, (16, 4), z, only=("grass",))
    p.rail([(x, y + 18, z) for x in range(300, 1700, 125)], 72, 15, "iron_l", "iron")
    p.willow(520, y + 120, z, 330, 300, 113); p.lamp(760, y + 90, 280, z); p.bench(900, y + 180, z); p.willow(1130, y + 110, z, 300, 280, 114); p.lamp(1390, y + 90, 280, z)


def draw(box, k, t=None):
    t = t or tones(); p = Quarter(t, box, k, "back"); behind(p); west(p); beyond_gate(p); canal(p); far_bank(p); return p


'''
s=s[:a]+new+s[b:]
# a few more things for the class
c='''    def bricks(self, x0, x1, y0, y1, seed=3):'''
more='''    def pine_tree(self, x, y, h, w, seed=1):
        self.tree(x, y, h, w, ("pine_a", "pine_b", "pine_c", "pine_d"), "pine_p", seed, leaf=9.0, specks=.02)

    def lowered(self, z, what, *a, **b):
        """Draws something that knows only the ground at z = 0 on a deeper ground."""
        d = z * 2.36 * self.k; whole = int(np.floor(d)); self.oy += whole
        try: what(*a, **b)
        finally: self.oy -= whole

    def tree_low(self, x, y, z, h, w, seed): self.lowered(z, self.tree, x, y, h, w, ("leaf_a", "leaf_b", "leaf_c", "leaf_d"), "leaf_p", seed, leaf=9.0, specks=.02)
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
        for x, h in zip(rs.uniform(x0, x1, n), rs.uniform(.2, 1, n)): self.on_y(y, x, x + rs.uniform(6, 22), z0, z0 + (z1 - z0) * h, tone)

'''
assert s.count(c)==1; s=s.replace(c,more+c); open(f,'w').write(s)
