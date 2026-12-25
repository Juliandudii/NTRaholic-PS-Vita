"""The houses, gardens and streets around the flat and its balcony. The flat is the upper storey of the house in the middle.

Centimetres; x = y = 0 is the outer upper left corner of the balcony, x runs along the railing (down to the right), y towards the street
(down to the left), z = 0 the ground, FLOOR the floor of the flat. The balcony scene shows the house with its roof; at home the upper storey
is open, so there the drawing ends below it and has a balcony of its own."""
import numpy as np
from land import Tones, rgb
from yard import Place

FLOOR = 300; X0, X1, YB, YF = -229, 1117, -657, -171.5; ROOF = FLOOR + 232
# where x = y = 0, z = FLOOR lies in the two places, in their own units (y upwards), and how large a pixel of the sprites is there
AT = dict(balcony=(-6.92, -.445, .01), home=(-16.889, -3.467, .015))


def tones():
    t = Tones(); A = t.add
    A("none", "000000")
    # lines: dark ones for the house itself, softer ones for everything that is further away
    A("pen", "35354a", "3b3240", "26243c", "141a30"); A("pen_f", "67688a", "6d5a62", "3b3757", "1f2742"); A("wire", "4a4a5e", "4f434c", "2c2a44", "171d33")
    for n, c, k in (("lawn", "93b866", 1), ("lawn_l", "a5c673", 1), ("lawn_d", "7ca158", 1), ("sand", "d9ccb2", 1), ("sand_d", "c4b59a", 1), ("road", "8d92a0", 1), ("road_l", "989dab", 1), ("road_d", "818694", 1), ("line", "e6e6e6", 1), ("walk", "c3c2c0", 1), ("walk_d", "aeadac", 1), ("kerb", "d6d5d2", 1), ("kerb_d", "9f9ea0", 1), ("deck", "b98f68", 1), ("deck_d", "9a7453", 1), ("soil", "8a6a55", 1), ("con", "bdbcb6", 1), ("con_d", "a5a49f", 1)):
        t.family(n, c)
    # the house: what the lamps at its doors and on the balcony light stays as bright as by day
    W = dict(shade=(.74, .77, .86), lit=(.40, .72, .97), warm=.12, tint=.3)
    for n, c in (("wall", "b4bcc3"), ("wall_d", "8a929d"), ("plinth", "8f949c"), ("plinth_d", "70757f")): t.family(n, c, **W)
    for n, c in (("bal", "bcbcb2"), ("bal_l", "938c85"), ("bal_d", "615e5d"), ("tread", "7d8492")): A(n, c, None, lit=.8, warm=.2, tint=.3)
    for n, c in (("iron_l", "6d7080"), ("iron", "4a4c5c"), ("iron_d", "363646"), ("pane", "aab2b3"), ("pane_l", "c0c7c8")): A(n, c, None, lit=.55, warm=.2, tint=.3)
    for n, c in (("frame", "5b5d6a"), ("trim", "d3d6d8"), ("trim_l", "b3b8bd"), ("trim_d", "868c96"), ("steel_l", "c9ced6"), ("steel_d", "8a92a0"), ("white", "eef0f3"), ("white_l", "d5d8de"), ("white_d", "a9aebb"), ("stone_l", "bab8b4"), ("stone_d", "94929a")): A(n, c, None, lit=.25, tint=.5)
    A("glass", "56606e", "6a5f5c", "443f58", "1f2940"); A("glass_l", "8fa3b5", "c0a48a", "6a5f86", "33415f")
    A("warm", "56606e", "6a5f5c", "f2c377", "f5c979"); A("warm_l", "8fa3b5", "c0a48a", "ffe0a0", "ffe3a6")                             # windows behind which somebody is at home
    A("cur", "dfe3e8", "e4cfae", "e9b56c", "ecbb72"); A("cur_d", "bcc3cd", "c8ae8e", "cf9355", "d29a5c"); A("curt", "c9cfd8", "d0b99a", "6d6689", "3a4561"); A("curt_d", "a9b1bf", "b39c80", "565074", "2f3954")
    A("bulb", "f3f1e4", "ffeec4", "fff0b8", "fff2c0"); A("door", "7c5a48", None, lit=.5); A("door2", "56697c", None, lit=.5); A("red", "c4574f"); A("blue", "5d79ab"); A("gold", "e0ac52"); A("tyre", "33343f"); A("lamp", "f5efd6"); A("sign", "dfe3e8", None, lit=.6)
    for n, c in (("van", "e4e7ea"), ("car", "7d9ab8")): A(n, c); A(n + "_l", [v * .88 for v in rgb(c)]); A(n + "_d", [v * .68 for v in rgb(c)])
    A("bark", "8f6f58"); A("bark_d", "6b5145")
    # leaves: the tones of the plants in the game, lifted a little because they stand further away
    for n, cs in (("leaf", ("a3cb6e", "7bae58", "578c4e", "3f7049", "3a5f4a")), ("pine", ("7fae6c", "5b9060", "417656", "31604e", "2c5146")), ("pink", ("f9dbe6", "efb6cd", "d993b4", "b8749a", "945a80")), ("lime", ("c2d977", "9fc25c", "79a24e", "5a8547", "4b7044"))):
        for k, c in zip("abcdp", cs): A(f"{n}_{k}", c)
    A("hyd_a", "b7c3ee"); A("hyd_b", "8b98d6"); A("rose_a", "f4b8c6"); A("rose_b", "d9839f"); A("sun_a", "f7e08a"); A("sun_b", "eab54a")
    A("plank", "a27a5c"); A("plank_d", "7d5a48"); A("gate", "8a5f45"); A("gate_d", "63453e"); A("cope", "f0f0ee"); A("block", "dedcd6"); A("block_d", "aeabab")
    for n, c in (("tile", "6f7686"), ("rust", "94695c"), ("moss", "73857c"), ("slate", "5f6f8c")):                                   # roofs: the slope towards us, the one behind, the one to the right, the joints, the caps
        q = np.array(rgb(c), float); A(n, q); A(n + "_b", q * 1.13); A(n + "_d", q * .80); A(n + "_n", q * .84); A(n + "_m", q * .68); A(n + "_c", q * 1.22)
    A("gutter", "b0b5bd"); A("gutter_d", "83899a"); A("felt", "a7adb4"); A("felt_l", "b6bbc1"); A("felt_d", "949aa3")
    for n, c in (("cream", "eadfc9"), ("peach", "e3c6b2"), ("sage", "c9d2c2"), ("mist", "ccd4dd"), ("oat", "d8c7a6")): A(n, c); A(n + "_d", [v * .76 for v in rgb(c)])
    return t


def windows_of(p, x0, x1, y0, y1, h, seed, lit=.45):
    """Windows for the two walls of an ordinary house of two storeys."""
    rs = np.random.RandomState(seed); w, d = x1 - x0, y1 - y0
    for z in (30, 30 + h / 2):
        n = max(2, int(w / 260))
        for i in range(n):
            c = x0 + w * (i + .5) / n; tall = z < 100 and i == n // 2; a = (95 if tall else 62) * (1 if rs.rand() < .7 else .7); on = rs.rand() < lit; g = ("warm", "warm_l", "cur") if on else ("glass", "glass_l", "curt")
            p.window("y", y1, c - a, c + a, z if tall else z + 62, z + (185 if tall else 168), 2, g[0], g[1], curtain=g[2] if rs.rand() < .8 else None, sill=not tall)
        m = max(1, int(d / 300))
        for i in range(m):
            c = y0 + d * (i + .5) / m; a = 48 if rs.rand() < .6 else 30; on = rs.rand() < lit; g = ("warm", "warm_l", "cur") if on else ("glass", "glass_l", "curt"); p.window("x", x1, c - a, c + a, z + 70, z + 160, 2, g[0], g[1], curtain=g[2] if rs.rand() < .7 else None)


def dwelling(p, x0, x1, y0, y1, wall, roof, kind, seed, h=520, up=170):
    """A house of the neighbourhood."""
    p.shade(x0, x1, y0, y1, h * .55); p.house(x0, x1, y0, y1, h, wall); windows_of(p, x0, x1, y0, y1, h, seed); p.on_y(y1, x0, x1, h * .5 - 4, h * .5 + 4, "trim_l", "pen_f"); p.on_x(x1, y0, y1, h * .5 - 4, h * .5 + 4, "trim_d", "pen_f"); p.pipe("y", y1, x0 + 14, 0, h - 8); p.pipe("x", x1, y0 + 16, 0, h - 8)
    if seed % 3 == 0: p.cooler(x0 + 40, y1 + 6)
    if seed % 3 == 1: p.cooler(x1 + 6, y1 - 130, side="x")
    if kind == "hip": p.hip_roof(x0, x1, y0, y1, h, up, roof)
    else: p.gable_roof(x0, x1, y0, y1, h, up, roof, wall, along=kind)


def wall(p, a, b, at, along="x", h=105, th=12, tone="block"):
    """A garden wall with its coping."""
    x0, x1, y0, y1 = (a, b, at, at + th) if along == "x" else (at, at + th, a, b); p.shade(x0, x1, y0, y1, h); p.box(x0, x1, y0, y1, 0, h, tone, tone, tone + "_d", "pen_f"); p.box(x0 - 2, x1 + 2, y0 - 3, y1 + 3, h, h + 8, "cope", "block", "block_d", "pen_f")


def streets(p):
    B = (-3400, 4200, -3900, 3400)
    p.on_z(0, *B, "lawn")
    # the street in front, the one to the right, the lane behind
    for y0, y1 in ((342, 802), (-2330, -1950)):
        p.on_z(0, B[0], B[1], y0 - 118, y1 + 118, "walk"); p.on_z(0, B[0], B[1], y0, y1, "road")
    p.on_z(0, 1534, 2230, B[2], B[3], "walk"); p.on_z(0, 1652, 2112, B[2], B[3], "road")
    for y0, y1 in ((342, 802), (-2330, -1950)): p.on_z(0, B[0], B[1], y0, y1, "road"); p.on_z(0, 1600, 2160, y0 - 60, y1 + 60, "road")
    # paving stones and kerbs
    def walk(x0, x1, y0, y1, seam="walk_d"): p.slabs(x0, x1, y0, y1, 60, 40, "walk", seam, shift=.5)
    for x0, x1 in ((-2600, 1600), (2160, 3200)): walk(x0, x1, 224, 326); p.on_z(0, x0, x1, 326, 342, "kerb", "kerb_d"); p.on_z(0, x0, x1, 802, 818, "kerb", "kerb_d"); walk(x0, x1, 818, 920); p.on_z(0, x0, x1, -2346, -2330, "kerb", "kerb_d"); p.on_z(0, x0, x1, -1950, -1934, "kerb", "kerb_d")
    for y0, y1 in ((-1890, 282), (862, 2600), (-3900, -2390)): p.on_z(0, 1636, 1652, y0, y1, "kerb", "kerb_d"); p.on_z(0, 2112, 2128, y0, y1, "kerb", "kerb_d"); walk(1534, 1636, y0, y1); walk(2128, 2230, y0, y1)
    # markings: a white line along each side, a stop line, a crossing
    for y in (366, 772): [p.on_z(0, a, b, y, y + 9, "line") for a, b in ((-3400, 1560), (2200, 4200))]
    for x in (1676, 2080): [p.on_z(0, x, x + 9, a, b, "line") for a, b in ((-1900, 250), (900, 3400), (-3900, -2400))]
    [p.on_z(0, 1500, 1532, y, y + 38, "line") for y in range(384, 770, 76)]; p.on_z(0, 1420, 1450, 386, 566, "line")
    [p.on_z(0, x, x + 38, 262, 294, "line") for x in range(1692, 2080, 76)]
    p.sown([(-3000, 342), (1600, 802)], "road_l", 900, 5, (13, 4), only=("road",)); p.sown([(-3000, 342), (1600, 802)], "road_d", 700, 6, (11, 3), only=("road",)); p.sown([(1652, -2600), (2112, 2600)], "road_l", 700, 7, (13, 4), only=("road",)); p.sown([(1652, -2600), (2112, 2600)], "road_d", 500, 8, (11, 3), only=("road",)); p.sown([(-3000, -2330), (3000, -1950)], "road_l", 600, 9, (13, 4), only=("road",))
    for x, y in ((-420, 640), (760, 470), (1880, -300)): p.face(p.ring((x, y, 0), 33), "walk_d", "pen_f"); p.face(p.ring((x, y, 0), 25), "road_d", "pen_f")
    p.on_z(0, 180, 330, 700, 772, "road_d", "road_l")


def grass(p, x0, x1, y0, y1, seed, n=None):
    a = [(x0, y0), (x1, y1)]; n = n or int((x1 - x0) * (y1 - y0) / 1700); p.sown(a, "lawn_l", n, seed, (22, 5), only=("lawn",)); p.sown(a, "lawn_d", n // 2, seed + 1, (16, 4), only=("lawn",)); p.tufts(a, ("lawn_d", "lawn_d", "leaf_b"), n, seed + 2, ("lawn", "lawn_l")); p.sown(a, "white", n // 7, seed + 3, (4, 3), only=("lawn",))


def around(p):
    """Everything that stands behind and beside the house, from far to near."""
    p.haze = .30
    grass(p, -2600, 1520, -1830, 210, 11); grass(p, -2600, 1520, -3300, -2460, 14); grass(p, 2250, 3400, -1830, 210, 17); grass(p, -2600, 1520, 930, 2200, 20)
    LOOK = [("cream", "tile"), ("sage", "rust"), ("mist", "slate"), ("peach", "tile"), ("oat", "moss")]
    # the far side of the lane
    for i, x in enumerate(range(-2700, 1400, 820)): w, r = LOOK[(i * 3 + 1) % 5]; dwelling(p, x, x + 640 - 40 * (i % 2), -3080, -2560, w, r, ("hip", "x", "y")[i % 3], 30 + i); p.shrub(x + 720, -2700, 190, 170, seed=60 + i)
    dwelling(p, 2320, 2960, -3080, -2560, "cream", "slate", "x", 41)
    # the row behind the house
    p.haze = .20
    wall(p, -2600, 1520, -1846); wall(p, -2600, 1520, -834 - 12)
    p.tree(-2360, -1240, 560, 420, seed=3); dwelling(p, -2160, -1500, -1700, -1130, "peach", "slate", "x", 21); p.tree(-1330, -1560, 520, 400, seed=5); dwelling(p, -1150, -480, -1720, -1100, "mist", "rust", "hip", 22)
    p.tree(-330, -1640, 560, 420, ("lime_a", "lime_b", "lime_c", "lime_d"), "lime_p", 6); p.cypress(-300, -1010, 330, 120, 7); p.cypress(-190, -1010, 300, 110, 8); dwelling(p, -90, 590, -1740, -1090, "cream", "tile", "hip", 24, up=190); p.cooler(320, -1084)
    p.tree(740, -1600, 600, 460, seed=9); p.shrub(690, -960, 120, 190, seed=10, flowers=("hyd_a", "hyd_b")); dwelling(p, 860, 1450, -1730, -1120, "sage", "rust", "x", 25); p.shrub(1000, -950, 100, 220, seed=12); p.shrub(1290, -960, 130, 200, seed=13, flowers=("rose_a", "rose_b"))
    dwelling(p, 2340, 3000, -1700, -1080, "oat", "tile", "y", 27); p.tree(2330, -830, 480, 360, seed=15)
    # to the left of the house
    p.haze = .16
    for x in (-1530, -680): wall(p, -834, 210, x, "y")
    p.tree(-2380, -520, 520, 400, seed=17); dwelling(p, -2260, -1650, -700, -90, "cream", "moss", "y", 28); p.tree(-1390, -640, 430, 330, ("pine_a", "pine_b", "pine_c", "pine_d"), "pine_p", 18); dwelling(p, -1290, -800, -690, -60, "oat", "tile", "y", 33); p.shrub(-1400, 40, 110, 180, seed=19); p.shrub(-1180, 60, 100, 200, seed=20, flowers=("hyd_a", "hyd_b")); p.shrub(-900, 60, 120, 190, seed=21)
    dwelling(p, 2340, 2980, -700, -90, "peach", "slate", "hip", 34)
    p.haze = 0.0


def glazed(p, x0, x1, y, z, h=158, lit=False, seed=0):
    """The sliding doors of a flat, like those on the balcony."""
    p.on_y(y, x0, x1, z, z + h, "frame", "pen"); m = (x0 + x1) / 2; g = ("warm", "warm_l", "cur") if lit else ("glass", "glass_l", "curt")
    for a, b in ((x0 + 6, m - 3), (m + 3, x1 - 6)):
        p.on_y(y, a, b, z + 5, z + h - 9, g[0], "pen"); p.on_y(y, a, b, z + h * .56, z + h - 9, g[1]); w = (b - a); c = (a, a + w * .34) if a < m - 40 else (b - w * .34, b); p.on_y(y, *c, z + 5, z + h - 9, g[2]); [p.on_y(y, c[0] + (c[1] - c[0]) * q, c[0] + (c[1] - c[0]) * (q + .1), z + 5, z + h - 9, g[2] + "_d") for q in (.2, .52, .84)]


def building(p, home):
    top = FLOOR - 8.5 if home else ROOF
    # behind it: a gravel path along the wall
    p.on_z(0, X0 - 440, 1534, YB - 176, YB, "sand"); p.on_z(0, X0 - 440, X0, YB, 210, "sand"); p.on_z(0, X1, 1534, YB - 176, 210, "con")
    for a, s in (([(-669, -833), (1534, -657)], 40), ([(-669, -657), (-229, 210)], 41)): p.sown(a, "sand_d", 500, s, (7, 3), only=("sand",)); p.sown(a, "walk", 260, s + 5, (6, 3), only=("sand",))
    p.shade(X0, X1, YB, YF, top * .5)
    p.box(X0, X1, YB, YF, 0, top, None, "wall", "wall_d"); p.on_y(YF, X0, X1, 0, 18, "plinth", "pen"); p.on_x(X1, YB, YF, 0, 18, "plinth_d", "pen")
    # below the balcony and the landings the wall lies in their shade: 14 cm of depth hide a bit of it, the shade goes on below
    for a, b, d in ((0, 880, 157), (X0, -10, 118), (950, X1, 118)): p.change([(a, YF, top if home else FLOOR - 8.5), (b, YF, top if home else FLOOR - 8.5), (b, YF, FLOOR - 8.5 - d * .95), (a, YF, FLOOR - 8.5 - d * .95)], "_s")
    # the ground floor
    p.door("y", YF, -195, -104, 196, "door"); p.door("y", YF, 1016, 1105, 196, "door2"); p.window("y", YF, -74, 30, 112, 176, 2, "warm", "warm_l", curtain=None); p.window("y", YF, 850, 952, 112, 176, 2); glazed(p, 76, 362, YF, 18, lit=True); glazed(p, 517, 803, YF, 18)
    for x in (-88, 1000): p.on_y(YF, x - 7, x + 7, 176, 196, "bulb", "pen"); p.pool((x, YF, 176), (150, 105, 62), "y", .9)
    p.pipe("y", YF, 440, 0, top); p.pipe("y", YF, -52 + 60, 0, top, 4)
    p.on_y(YF, 470, 500, 128, 168, "white_l", "pen"); p.on_y(YF, 475, 495, 146, 162, "glass_l", "pen"); p.on_y(YF, -100 + 62, -80 + 62, 60, 92, "white_l", "pen")
    # the side
    x = X1; p.window("x", x, -520, -430, 105, 175, 2, "glass", "glass_l", curtain="curt"); p.window("x", x, -330, -270, 120, 170, 1, "warm", "warm_l"); p.pipe("x", x, YB + 14, 0, top); p.on_x(x, -400, -372, 96, 140, "white_d", "pen"); p.on_x(x, -394, -378, 118, 134, "glass_l", "pen"); p.pipe("x", x, -386, 18, 96, 3)
    if not home:
        p.window("x", x, -520, -430, FLOOR + 85, FLOOR + 155, 2, "warm", "warm_l", curtain="cur"); p.window("x", x, -330, -270, FLOOR + 100, FLOOR + 150, 1); p.on_x(x, YB, YF, FLOOR - 12, FLOOR - 2, "trim_d", "pen"); p.on_y(YF, X0, X1, FLOOR - 12, FLOOR - 2, "trim_l", "pen")
        p.door("y", YF, -195, -104, 176, "door", FLOOR); p.door("y", YF, 1016, 1105, 176, "door2", FLOOR); p.window("y", YF, -74, -18, FLOOR + 92, FLOOR + 150, 1, "warm", "warm_l"); p.window("y", YF, 906, 990, FLOOR + 92, FLOOR + 150, 2)
        for q in (-88, 1000): p.on_y(YF, q - 7, q + 7, FLOOR + 158, FLOOR + 176, "bulb", "pen")
        # at night the lamps of the balcony and the doors light the wall around them; next to the balcony it is as bright as the balcony itself
        p.change([(-150, YF, FLOOR - 60), (X1, YF, FLOOR - 60), (X1, YF, ROOF), (-150, YF, ROOF)], "_1"); p.change([(-229, YF, FLOOR - 26), (1060, YF, FLOOR - 26), (1060, YF, ROOF - 18), (-229, YF, ROOF - 18)], "_2"); p.change([(-120, YF, FLOOR), (960, YF, FLOOR), (960, YF, ROOF - 34), (-120, YF, ROOF - 34)], "_3")
        p.on_y(YF, X0, X1, ROOF - 16, ROOF, "trim_l", "pen"); p.on_x(X1, YB, YF, ROOF - 16, ROOF, "trim_d", "pen"); p.hip_roof(X0, X1, YB, YF, ROOF, 135, "tile", over=30)
    # the two landings with their stairs at the ends of the house
    for a, b, way in ((X0, -10, -1), (950, X1, 1)):
        for q in (a + 8, b - 8): p.box(q - 5, q + 5, -60, -50, 0, FLOOR - 9, None, "iron", "iron_d")
        p.box(a, b, YF if not home else -157, -50, FLOOR - 9, FLOOR, "bal", "bal_l", "bal_d")
        out = [(b, YF + 6, FLOOR), (b, -54, FLOOR), (a, -54, FLOOR)] if way < 0 else [(b, -54, FLOOR), (a, -54, FLOOR), (a, YF + 6, FLOOR)]
        p.rail(out[:2] if way < 0 else out[1:], 84); p.stairs(X0 if way < 0 else X1, FLOOR, 25, 15, -150, -56, way); p.rail(out[1:] if way < 0 else out[:2], 84)


def balcony(p):
    """The balcony as it looks from the flat's side of things: the same size, colours and parts as in its own scene."""
    z = FLOOR; p.box(0, 880, -157, 0, z - 8.5, z, "bal", "bal_l", "bal_d")
    p.box(24, 84, -140, -80, z, z + 84, "white", "white_l", "white_d"); p.face(p.ring((84, -110, z + 40), 21, "x"), "steel_d", "pen"); p.face(p.ring((84, -110, z + 40), 14, "x"), "glass", "pen"); p.on_x(84, -134, -112, z + 68, z + 78, "glass", "pen")
    p.box(590, 648, -140, -78, z, z + 88, "white", "white_l", "white_d"); p.on_z(z + 88, 598, 640, -134, -92, "frame", "pen"); p.on_x(648, -136, -84, z + 72, z + 82, "steel_l", "pen")
    p.face([(440, -157, z + 160), (440, -8, z + 160), (440, -8, z), (440, -157, z)], "pane", "pen"); p.box(438, 442, -157, -4, z + 160, z + 166, "pane_l", "pane_l", "pane")
    for x in (690, 800): p.band((x, -110, z), (x, -110, z + 132), 1.6, "iron"); p.band((x, -128, z + 3), (x, -92, z + 3), 1.6, "iron")
    p.band((690, -110, z + 132), (800, -110, z + 132), 1.6, "iron")
    for a, w, tone, dark in ((712, 24, "steel_d", "frame"), (746, 20, "curt", "curt_d"), (774, 22, "leaf_a", "leaf_b")): p.face([(a, -110, z + 124), (a + w, -110, z + 124), (a + w + 2, -110, z + 78), (a - 2, -110, z + 76)], tone, "pen"); p.lines([(a + w * .6, -110, z + 118), (a + w * .55, -110, z + 80)], dark)
    for x, s, h in ((822, 71, 50), (856, 72, 78)): p.box(x - 10, x + 10, -34, -14, z, z + 20, "gate_d", "red", "gate"); a = p.leafy([(0, 20, 17), (-12, 34, 15), (12, 36, 16), (0, h, 17)], ("leaf_b", "leaf_c", "leaf_d", "leaf_p"), "leaf_p", s, 6.0); p.stamp(a, x, -24, z + 16)
    def rail(a, b, n):
        a, b = np.array(a, float), np.array(b, float); u = np.array([0, 0, 1.0]); p.face([tuple(a + u * 5), tuple(b + u * 5), tuple(b + u * 70), tuple(a + u * 70)], "pane", "pen")
        for i in range(n):
            q, r = a + (b - a) * (i + .16) / n, a + (b - a) * (i + .42) / n; p.face([tuple(q + u * 66), tuple(r + u * 66), tuple(r + (a - b) / n * .0 + u * 8), tuple(q + u * 8)], "pane_l")
        for i in range(n + 1): q = a + (b - a) * i / n; p.band(q, q + u * 72, 3.6, "iron_d")
        p.band(a + u * 3, b + u * 3, 3.4, "iron_d")
    def beam(x0, x1, y0, y1): p.box(x0, x1, y0, y1, z + 70, z + 75.5, "frame", "iron_d", "pen")
    rail((5, -157, z), (5, -5, z), 1); beam(-2, 10, -157, 0); rail((875, -5, z), (875, -157, z), 1); beam(870, 882, -157, 0); rail((5, -4, z), (435, -4, z), 4); rail((445, -4, z), (875, -4, z), 4); beam(-2, 437, -9, 1); beam(443, 882, -9, 1)


def front(p):
    """What lies between the house and the street."""
    grass(p, -96, 1236, -14, 200, 90, 330); grass(p, 880, 1100, YF, 0, 91, 40); grass(p, -96, -12, -172, 0, 92, 20)
    p.slabs(-10, 880, YF, -20, 60, 60, "con", "con_d"); p.box(-10, 880, -22, -14, 0, 8, "kerb", "kerb", "kerb_d", "pen_f"); p.change([(0, YF, 0), (980, YF, 0), (980, -60, 0), (0, -60, 0)], "_s")
    p.box(76, 362, YF, -110, 0, 16, "deck", "deck_d", "deck_d", "pen_f"); [p.lines([(76, y, 16), (362, y, 16)], "deck_d") for y in (-156, -141, -126)]
    p.box(517, 803, YF, -110, 0, 16, "deck", "deck_d", "deck_d", "pen_f"); [p.lines([(517, y, 16), (803, y, 16)], "deck_d") for y in (-156, -141, -126)]
    p.cooler(384, -168); p.shrub(-70, -140, 78, 120, seed=22, flowers=("hyd_a", "hyd_b")); p.shrub(470, -128, 74, 90, seed=23, flowers=("rose_a", "rose_b")); p.shrub(880, -140, 80, 110, seed=24, flowers=("hyd_a", "hyd_b"))
    # stepping stones from the stairs to the gates
    for x0, x1 in ((-560, -500), (1240, 1300)):
        for y in range(-40, 200, 46): p.on_z(0, x0, x1, y, y + 36, "walk", "walk_d")
    [p.on_z(0, x, x + 40, 20, 62, "walk", "walk_d") for x in range(-480, 30, 58)]
    p.pool((219, -60, 0), (210, 150, 95), squash=.62)
    p.shrub(420, 40, 86, 150, seed=26); p.shrub(560, 60, 70, 130, seed=27, flowers=("sun_a", "sun_b")); p.shrub(720, 50, 92, 160, seed=28); p.shrub(900, 70, 78, 140, seed=29, flowers=("rose_a", "rose_b"))
    p.tree(70, 118, 330, 300, ("pink_a", "pink_b", "pink_c", "pink_d"), "pink_p", 31, leaf=10.0, specks=.09)
    p.sown([(-90, 20), (330, 208)], "pink_a", 90, 33, (6, 3), only=("lawn", "lawn_l", "lawn_d", "walk")); p.sown([(-90, 20), (330, 208)], "pink_b", 50, 34, (5, 3), only=("lawn", "lawn_l", "lawn_d", "walk"))
    # to the street: a white wall with a wooden gate, further on a hedge with a fence behind it
    wall(p, -668, -574, 210); wall(p, -486, 300, 210); p.shade(-566, -494, 212, 218, 100); p.fence(-566, -494, 216, 104, "gate", 12); [p.box(x - 7, x + 7, 208, 224, 0, 118, "cope", "block", "block_d", "pen_f") for x in (-574, -486)]; p.box(-470, -440, 224, 236, 60, 92, "red", "red", "gate_d")
    p.fence(312, 1228, 196, 118, "plank", 17); p.hedge(312, 1216, 204, 226, 78, 35); [p.box(x - 7, x + 7, 208, 224, 0, 118, "cope", "block", "block_d", "pen_f") for x in (1228, 1312)]; p.shade(1236, 1304, 212, 218, 100); p.fence(1236, 1304, 216, 104, "gate", 12); wall(p, 1320, 1534, 210)


def side(p):
    """To the right of the house: places for a car and bicycles, then the wall to the other street."""
    [p.on_z(0, x, x + 7, -640, -330, "line") for x in (1180, 1350, 1520)]; p.van(1206, -610, 280, 130, "van", "y"); wall(p, -834, -250, 1522, "y"); wall(p, 40, 222, 1522, "y")
    p.bicycle(1398, -600, "blue", "y"); p.bicycle(1448, -604, "red", "y"); p.shrub(1440, 60, 96, 150, seed=36, flowers=("hyd_a", "hyd_b")); p.cypress(1490, 150, 230, 90, 37)


def across(p):
    """The other side of the street and what stands along it."""
    p.haze = .10
    p.lamp(-300, 300); p.pole(-860, 296); p.pole(-2060, 296); p.pole(1590, -1270)
    for dx, z in ((-60, 802), (60, 802), (-20, 747)): p.wire((-3260 + dx, 296, z), (-2060 + dx, 296, z)); p.wire((-2060 + dx, 296, z), (-860 + dx, 296, z))
    wall(p, -2600, 1520, 936); wall(p, 2240, 3300, 936); LOOK = [("mist", "tile"), ("cream", "rust"), ("sage", "slate"), ("peach", "moss")]
    for i, x in enumerate((-2380, -1560, -740, 80, 900, 2360)): w, r = LOOK[i % 4]; p.tree(x - 90, 1240, 430, 330, seed=80 + i); dwelling(p, x, x + 620, 1130, 1700, w, r, ("y", "hip", "x")[i % 3], 50 + i); p.shrub(x + 300, 1010, 100, 190, seed=70 + i)
    p.lamp(1580, 990, arm=(60, 0)); p.lamp(2180, 180, arm=(-60, 0))


def draw(box, k, home, t=None):
    """box in pixels of the sprites, counted from x = y = 0 at the height of the flat's floor."""
    t = t or tones(); up = FLOOR * 2.36; p = Place(t, (box[0], box[1] - up, box[2], box[3] - up), k, "lawn"); streets(p); around(p); building(p, home); front(p)
    if home: balcony(p)
    side(p); across(p); return p


def outline(home):
    """What the house hides of the things behind it, in upright strips from left to right: where each begins and ends, and the two lines (each through two points) between which it lies. The last value: a point on the
    foot of its front, what lies further towards the street is never hidden."""
    front = ((X0, YF, 0), (X1, YF, 0)); end = ((X1, YF, 0), (X1, YB, 0)); a = lambda p: (p[0] - p[1]) * 1.93
    if home: h = FLOOR - 8.5; left, back = ((X0, YF, h), (X0, YB, h)), ((X0, YB, h), (X1, YB, h)); return [(a(left[0]), a(left[1]), left, front), (a(back[0]), a(front[1]), back, front), (a(end[0]), a(end[1]), back, end)], front[0]
    o = 30; h = ROOF + 2; x0, x1, y0, y1 = X0 - o, X1 + o, YB - o, YF + o; left, back = ((x0, y1, h), (x0, y0, h)), ((x0, y0, h), (x1, y0, h)); eave, side_ = ((x0, y1, h - 9), (x1, y1, h - 9)), ((x1, y1, h - 9), (x1, y0, h - 9))
    return [(a(left[0]), a(front[0]), left, eave), (a(front[0]), a(left[1]), left, front), (a(left[1]), a(front[1]), back, front), (a(end[0]), a(end[1]), back, end), (a(end[1]), a(back[1]), back, side_)], front[0]


if __name__ == "__main__":
    import sys, time
    from PIL import Image
    a = time.time(); box = [float(v) for v in sys.argv[2:6]]; k = float(sys.argv[6]); home = sys.argv[7] == "home"; look = int(sys.argv[8]) if len(sys.argv) > 8 else 0; t = tones(); p = draw(box, k, home, t); Image.fromarray(np.clip(t.colours(look)[p.px] + .5, 0, 255).astype(np.uint8)).save(sys.argv[1]); print(p.px.shape, len(t.table), "materials", round(time.time() - a, 1), "s")
