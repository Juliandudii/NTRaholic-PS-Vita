"""Small things: what the flower boxes bring, the courier's gear, the figures of the capsule machine, the signs of the scratch cards, the weather
and the badges of the trophies. Drawn with sprite.py like the goods in the game's own shop; each of them is a function that draws on a sheet of
44 x 44 units, so the same thing comes in a small and in a large size, both with a pen of one pixel."""
from sprite import *

LIME, TEAL, SKY = [rgb(c) for c in ("c6e05a", "8fbf3a", "5b8a2e")], [rgb(c) for c in ("7fd0c4", "4a9c94", "2f6a6a")], [rgb(c) for c in ("d5ecf5", "a9d3e8", "7ca2e2")]
BRICK, ORANGE, VIOLET = [rgb(c) for c in ("d98a52", "b5633a", "7c3f2a")], [rgb(c) for c in ("f2a04a", "dd7a2c", "a4521f")], [rgb(c) for c in ("a98bd6", "7d62b0", "523f80")]
BRONZE, SILVER, GOLDEN = [rgb(c) for c in ("e6ac7c", "c57f4b", "8a5230")], [rgb(c) for c in ("f1f1f6", "bac2c8", "7f8a9c")], [GOLD[0], GOLD[1], GOLD[2]]
EYES = BLACK


def eyes(s, x, y, d, r=1.1):
    for q in (-d, d): s.fill(s.oval(x + q, y, r, r * 1.35), EYES)


def blade(s, a, b, wide, tones, rib=True):
    """A leaf or a feather from a to b."""
    a, b = np.array(a, float), np.array(b, float); u = b - a; v = np.array([-u[1], u[0]]) / np.hypot(*u) * wide; q = lambda t, w: tuple(a + u * t + v * w)
    m = s.part(s.blob([(*q(0, 0), 1), q(.3, .8), q(.62, .85), (*q(1, 0), 1), q(.62, -.85), q(.3, -.8)]), tones[0], (s.poly([q(-.1, 0), q(1.1, 0), q(1.1, 2), q(-.1, 2)]), tones[1]))
    if rib: s.ink([q(.05, 0), q(.9, 0)], tones[2], inside=m, smooth=False)
    return m


# ---- what grows
def radish(s):
    for b, w in (((9, 6), 4.5), ((34, 5), 4.5), ((21, 2), 5)): blade(s, (22, 20), b, w, LEAF)
    root = s.blob([(22, 17), (32, 20), (34, 28), (28, 35), (23, 40, 1), (18, 35), (10, 29), (12, 20)]); s.part(root, rgb("e05a80"), (s.lit(root, 4, 3), rgb("b03a62"))); s.fill(s.blob([(17, 34), (28, 34), (24, 42), (21, 42)]) & root, WHITE[1]); s.fill(s.oval(17, 23, 2, 3, 25) & root, rgb("f7b5c6"))


def basil(s):
    s.part(s.tube([(22, 41), (22, 26), (21, 16)], 1.1, .8), LEAF[2])
    for b, w in (((5, 33), 5), ((39, 32), 5), ((6, 19), 5.5), ((38, 18), 5.5)): blade(s, (22, 30 if b[1] > 25 else 21), b, w, LEAF[1:])
    for b, w in (((12, 7), 5), ((32, 6), 5), ((22, 3), 5)): blade(s, (22, 18), b, w, LEAF)


def tomato(s):
    m = s.blob([(22, 11), (34, 12), (40, 22), (36, 34), (22, 39), (8, 34), (4, 22), (10, 12)]); s.part(m, RED[1], (s.lit(m, 5, 5), RED[2]), (s.oval(13, 19, 3.2, 4.5, 30), RED[0])); s.fill(s.oval(12.500, 17.500, 1.3, 2, 30), WHITE[0])
    star = s.poly([(22, 14), (13, 18), (17, 12), (8, 9), (18, 9), (20, 4), (24, 4), (26, 9), (36, 9), (27, 12), (31, 18)]); s.part(star, LEAF[1], (s.lit(star, 1, 2), LEAF[2]))


def chili(s):
    for q, tone in (((9, 3), RED), ((-2, 0), RED)):
        way = [(26 + q[0], 11 + q[1]), (28 + q[0], 22 + q[1]), (20 + q[0], 33 + q[1]), (8 + q[0], 38 + q[1])]; m = s.tube(way, 5, .7); s.part(m, tone[1], (s.lit(m, 3, 2), tone[2])); s.fill(s.tube([(23.500 + q[0], 13 + q[1]), (25 + q[0], 21 + q[1])], .8, .8) & m, WHITE[0])
        cap = s.blob([(20 + q[0], 11 + q[1]), (22 + q[0], 7 + q[1]), (27 + q[0], 5 + q[1]), (32 + q[0], 9 + q[1]), (31 + q[0], 13 + q[1]), (26 + q[0], 11 + q[1])]); s.part(cap, LEAF[1]); s.part(s.tube([(27 + q[0], 6 + q[1]), (29 + q[0], 1 + q[1])], 1.2, 1.2), LEAF[2])


def berry(s):
    m = s.blob([(22, 11), (33, 11), (37, 19), (31, 31), (22, 40), (13, 31), (7, 19), (11, 11)]); s.part(m, RED[1], (s.lit(m, 5, 4), RED[2]), (s.oval(14, 17, 2.4, 3.6, 25), RED[0]))
    for x, y in ((14, 24), (20, 19), (27, 18), (33, 21), (22, 27), (28, 27), (17, 31), (24, 34)): s.fill(s.oval(x, y, .8, 1.3), GOLD[0])
    star = s.poly([(22, 17), (15, 16), (10, 18), (10, 12), (5, 9), (15, 9), (21, 6), (30, 9), (39, 9), (34, 12), (34, 18), (29, 16)]); s.part(star, LEAF[1], (s.lit(star, 1, 2), LEAF[2])); s.part(s.tube([(22, 8), (24, 2)], 1.2, 1.2), LEAF[2])


def rose(s):
    P = [rgb(c) for c in ("e08aa0", "c45a78", "8d3452")]; s.part(s.tube([(22, 42), (22, 26)], 1.3, 1.3), LEAF[2]); blade(s, (22, 38), (7, 32), 4.5, LEAF[1:]); blade(s, (22, 35), (38, 29), 4.5, LEAF)
    m = s.blob([(9, 13), (13, 5), (22, 3), (31, 5), (35, 13), (32, 23), (22, 28), (12, 23)]); s.part(m, P[0], (s.lit(m, 4, 4), P[1])); s.fill(s.oval(14, 10, 2, 1.4, -30), rgb("f2c0cc"))
    for l in ([(22, 14), (25, 12), (24, 9), (19, 9), (16, 13), (19, 18), (25, 18), (29, 13), (26, 7)], [(10, 15), (16, 23), (24, 23), (32, 17)]): s.ink(l, P[2], inside=m)


# ---- the courier's gear
def bag(s):
    at = s.iso(22, 25); s.box(at, 0, 0, 0, 17, 17, 21, GOLD[0], GOLD[1], GOLD[2]); m = s.px[..., 3] > 0
    s.part(s.poly([at(3, 17, 17), at(14, 17, 17), at(14, 17, 7), at(3, 17, 7)]), WHITE[1], (s.poly([at(3, 17, 10), at(14, 17, 10), at(14, 17, 7), at(3, 17, 7)]), WHITE[2]))
    for a, b in ((4, 6), (11, 13)): s.fill(s.poly([at(17, a, 21), at(17, b, 21), at(17, b, 0), at(17, a, 0)]) & m, DARK[2])
    s.part(s.tube([at(8.500, 4, 21), at(8.500, 8.500, 26), at(8.500, 13, 21)], 1.2, 1.2), DARK[2]); s.ink([at(0, 17, 21), at(17, 17, 21), at(17, 0, 21)], inside=m, smooth=False)


def propeller(s):
    shaft = s.rect(19, 18, 6, 18); s.part(shaft, STEEL[1], (s.rect(23, 18, 3, 18), STEEL[2])); base = s.oval(22, 37, 11, 4); s.part(base, STEEL[1], (s.lit(base, 3, 2), STEEL[2]))
    for d in (-1, 1): w = s.blob([(22, 14), (22 + 6 * d, 9 if d > 0 else 12), (22 + 18 * d, 8 if d > 0 else 14), (22 + 20 * d, 12 if d > 0 else 18), (22 + 14 * d, 16 if d > 0 else 21), (22, 19)]); s.part(w, SKY[0], (s.lit(w, 0, 2), SKY[1]))
    hub = s.oval(22, 15, 5, 5); s.part(hub, RED[1], (s.lit(hub), RED[2]), (s.oval(20.500, 13.500, 1.3, 1.3), WHITE[0]))


def battery(s):
    s.part(s.rect(16, 3, 12, 6), STEEL[1], (s.rect(24, 3, 5, 6), STEEL[2])); m = s.poly([(9, 8), (35, 8), (35, 40), (9, 40)]); s.part(m, DARK[1], (s.rect(29, 8, 7, 33), DARK[2]), (s.rect(10, 9, 2, 30), DARK[0])); win = s.rect(13, 13, 18, 22); s.part(win, DARK[4])
    for i in range(4): s.fill(s.rect(14, 30.500 - i * 5, 16, 3.6), (LEAF[0], LEAF[0], LEAF[0], LEAF[2])[i])
    bolt = s.poly([(24, 14), (16, 25), (21, 25), (19, 34), (28, 22), (23, 22)]); s.part(bolt, GOLD[0], (s.lit(bolt, 1, 1), GOLD[1]))


def magnet(s):
    t = s.poly([(6, 5), (16, 5), (16, 20), (19, 25), (25, 25), (28, 20), (28, 5), (38, 5), (38, 22), (33, 34), (22, 39), (11, 34), (6, 22)]); s.part(t, RED[1], (s.lit(t, 4, 4), RED[2]), (s.rect(8, 6, 2, 17), RED[0]))
    for x in (6, 28): q = s.rect(x, 5, 10, 8); s.fill(q, WHITE[1]); s.fill(q & s.rect(x + 6, 5, 5, 8), WHITE[2]); s.ink([(x, 13), (x + 9.900, 13)], smooth=False)
    for a, b, c in (((21.500, 2), (19.500, 7), (24, 9)), ((24, 9), (21, 13), (22, 17))): s.ink([a, b, c], GOLD[1], smooth=False)


def helmet(s):
    m = s.blob([(5, 26), (8, 13), (20, 6), (33, 10), (39, 21), (38, 32), (28, 37), (12, 36)]); s.part(m, GOLD[1], (s.lit(m, 4, 4), GOLD[2]), (s.blob([(10, 20), (14, 12), (21, 9), (17, 14), (13, 22)]), GOLD[0]))
    v = s.blob([(19, 17, 1), (33, 14), (41, 19, 1), (40, 28, 1), (30, 30), (18, 27, 1)]); s.part(v, SKY[2], (s.poly([(24, 13), (30, 13), (24, 32), (18, 32)]), SKY[1]), (s.lit(v, 2, 3), BLUE[1])); s.part(s.oval(18.500, 23, 3, 4), STEEL[1], (s.oval(19.500, 24, 2, 3), STEEL[2])); s.part(s.poly([(8, 33), (30, 34), (29, 38), (10, 38)]), DARK[2])


def spray(s):
    can = s.rect(14, 17, 17, 24); s.part(can, PINK[1], (s.rect(25, 17, 7, 25), PINK[2]), (s.rect(16, 17, 2, 24), PINK[0])); s.part(s.poly([(14, 17), (17, 11), (28, 11), (31, 17)]), STEEL[1], (s.poly([(25, 11), (28, 11), (31, 17), (27, 17)]), STEEL[2])); s.part(s.rect(19, 5, 7, 6), WHITE[1], (s.rect(23, 5, 4, 6), WHITE[2]))
    s.part(s.rect(14, 24, 17, 10), WHITE[1], (s.rect(26, 24, 6, 10), WHITE[2]))
    for i, c in enumerate((RED[1], GOLD[1], LEAF[0], BLUE[0])): s.fill(s.rect(15 + i * 4, 26, 3, 6), c)
    for i, c in enumerate((RED[1], GOLD[1], LEAF[0])): s.fill(s.tube([(17, 6.500 + i * 1.6), (11, 4 + i * 2.6), (6, 7 + i * 3), (1, 4 + i * 4)], .9, 1.1), c)


# ---- the scratch cards
def clover(s):
    s.part(s.tube([(22, 22), (25, 32), (31, 40)], 1.2, 1.4), LEAF[2])
    for a in (45, 135, 225, 315):
        q = lambda x, y: (22 + x * np.cos(np.radians(a)) - y * np.sin(np.radians(a)), 20 + x * np.sin(np.radians(a)) + y * np.cos(np.radians(a))); m = s.blob([(*q(0, 0), 1), q(7, -8), q(14, -8), (*q(14, 0), 1), q(14, 8), q(7, 8)]); s.part(m, LEAF[1], (s.lit(m, 3, 3), LEAF[2]), (s.lit(m, -2, -2), LEAF[0])); s.ink([q(2, 0), q(11, 0)], LEAF[2], inside=m, smooth=False)


def crown(s):
    m = s.poly([(5, 34), (3, 11), (13, 20), (22, 6), (31, 20), (41, 11), (39, 34)]); s.part(m, GOLD[1], (s.lit(m, 4, 0) | s.rect(0, 30, 44, 6), GOLD[2]), (s.poly([(8, 28), (7, 18), (12, 23), (13, 28)]), GOLD[0])); s.part(s.rect(6, 33, 32, 6), GOLD[1], (s.rect(6, 36, 32, 3), GOLD[2]))
    for x, y in ((3.500, 10), (22, 5), (40.500, 10)): s.part(s.oval(x, y, 2.6, 2.6), RED[1])
    for x, c in ((13, BLUE[0]), (22, RED[1]), (31, BLUE[0])): s.fill(s.oval(x, 36, 1.7, 1.7), c)


def bell(s):
    s.part(s.oval(22, 37, 4.5, 4), GOLD[2]); m = s.blob([(22, 5), (30, 8), (34, 18), (35, 28), (40, 35, 1), (4, 35, 1), (9, 28), (10, 18), (14, 8)]); s.part(m, GOLD[1], (s.lit(m, 5, 2), GOLD[2]), (s.blob([(14, 14), (18, 9), (18, 26), (12, 30)]), GOLD[0])); s.ink([(9, 29), (35, 29)], GOLD[3], inside=m, smooth=False); s.part(s.oval(22, 5, 3, 2.6), GOLD[1])


def star5(x, y, r, q=.44, turn=0):
    return [(x + np.sin(np.radians(i * 36 + turn)) * (r if i % 2 == 0 else r * q), y - np.cos(np.radians(i * 36 + turn)) * (r if i % 2 == 0 else r * q)) for i in range(10)]


def star(s, tones=GOLD):
    m = s.poly(star5(22, 23.500, 20, .5)); s.part(m, tones[1], (s.poly([(22, 23.500), *star5(22, 23.500, 20, .5)[1:6]]), tones[2]), (s.poly(star5(20, 21, 9, .5)), tones[0]))


def heart(s, tones=RED):
    m = s.blob([(22, 13, 1), (28, 6), (37, 7), (41, 16), (36, 27), (22, 40, 1), (8, 27), (3, 16), (7, 7), (16, 6)]); s.part(m, tones[1], (s.lit(m, 5, 4), tones[2])); s.fill(s.oval(12, 14, 3, 4, 30), tones[0]); s.fill(s.oval(11, 12.500, 1.4, 1.8, 30), WHITE[0])


# ---- the figures of the capsule machine
def takoyaki(s):
    for x, y in ((12, 19), (31, 19), (21.500, 15)):
        m = s.oval(x, y, 9, 8.5); s.part(m, BRICK[1], (s.lit(m, 3, 3), BRICK[2]), (s.oval(x - 3, y - 3, 2.4, 2), BRICK[0])); s.fill(s.blob([(x - 6, y - 4), (x, y - 7), (x + 6, y - 3), (x + 4, y), (x, y - 2), (x - 4, y)]) & m, WOOD[4]); s.fill(s.rect(x - 2, y - 6, 2, 1) | s.rect(x + 2, y - 4, 2, 1), LEAF[0])
    m = s.poly([(2, 23), (42, 23), (37, 39), (7, 39)]); s.part(m, WOOD[0], (s.rect(0, 33, 44, 8), WOOD[1])); eyes(s, 22, 30, 5); s.ink([(20, 33), (22, 34), (24, 33)], EYES)
    s.part(s.tube([(36, 3), (28, 17)], .8, .8), WOOD[1])


def ramen(s):
    s.part(s.oval(22, 19, 18, 7), GOLD[1], (s.oval(22, 21, 14, 4), GOLD[2])); s.part(s.oval(14, 15, 6, 5), WHITE[1], (s.oval(14, 15, 3, 2.6), ORANGE[0])); s.part(s.rect(26, 6, 9, 13), LEAF[3]); s.part(s.oval(22, 14, 4.5, 3.5), rgb("dca3a0"), (s.oval(22, 14, 2, 1.5), WHITE[0]))
    m = s.blob([(3, 20, 1), (41, 20, 1), (37, 31), (29, 38), (15, 38), (7, 31)]); s.part(m, RED[1], (s.lit(m, 4, 3), RED[2]), (s.rect(4, 22, 36, 2), WHITE[1])); eyes(s, 22, 28, 6); s.ink([(20, 31), (22, 32), (24, 31)], EYES); s.part(s.rect(14, 38, 16, 3), RED[2])
    s.part(s.tube([(39, 4), (24, 17)], .7, .7), WOOD[1]); s.part(s.tube([(42, 8), (27, 18)], .7, .7), WOOD[1])


def dango(s):
    s.part(s.rect(20.500, 2, 3, 40), WOOD[1], (s.rect(22, 2, 2, 40), WOOD[2]))
    for y, c, d in ((10, rgb("dca3a0"), rgb("c4776a")), (21, WHITE[1], WHITE[2]), (32, LEAF[0], LEAF[1])): m = s.oval(22, y, 9.5, 6.5); s.part(m, c, (s.lit(m, 3, 3), d)); s.fill(s.oval(17, y - 2, 1.6, 1.1), WHITE[0])
    eyes(s, 22, 21, 4); s.ink([(21, 23), (23, 23)], EYES, smooth=False)


def taiyaki(s):
    t = s.blob([(30, 22), (37, 12), (43, 11, 1), (40, 22), (43, 33, 1), (37, 32)]); s.part(t, BRICK[1], (s.rect(30, 22, 14, 14), BRICK[2])); m = s.blob([(2, 23), (8, 12), (20, 9), (31, 15), (34, 22), (31, 29), (20, 35), (8, 32)]); s.part(m, BRICK[0], (s.lit(m, 3, 5), BRICK[1]), open=t)
    for x, y in ((18, 16), (25, 18), (21, 23), (28, 24), (17, 29), (24, 30)): s.ink([(x - 2, y - 2), (x + 1, y), (x - 2, y + 3)], BRICK[2], inside=m)
    s.fill(s.oval(9, 19, 1.5, 1.8), EYES); s.ink([(3, 26), (7, 26)], EYES, inside=m, smooth=False); s.ink([(13, 12), (14, 21), (12, 32)], BRICK[2], inside=m)


def onigiri(s):
    m = s.blob([(22, 3), (28, 7), (39, 28), (38, 37), (30, 40), (14, 40), (6, 37), (5, 28), (16, 7)]); s.part(m, WHITE[1], (s.lit(m, 4, 4), WHITE[2])); s.fill(s.oval(17, 12, 1.5, 3, 25), WHITE[0]); w = s.rect(14, 27, 16, 14) & m; s.part(w, LEAF[3], (s.rect(25, 27, 6, 14), rgb("1a3a30"))); eyes(s, 22, 21, 5); s.ink([(20, 24), (22, 25), (24, 24)], EYES)


def soda(s):
    s.part(s.tube([(27, 14), (31, 1)], 1, 1), RED[1]); m = s.poly([(8, 13), (36, 13), (32, 41), (12, 41)]); s.part(m, LEAF[0], (s.rect(27, 13, 10, 30), LEAF[1]), (s.poly([(11, 17), (13, 17), (15, 38), (13, 38)]), LIME[0])); i = s.oval(20, 11, 9, 7); s.part(i, WHITE[1], (s.lit(i, 3, 3), WHITE[2])); s.part(s.oval(27, 5, 3.2, 3), RED[1]); s.ink([(28, 3), (31, 0)], LEAF[2], smooth=False)
    eyes(s, 22, 26, 5); s.ink([(20, 29), (22, 30), (24, 29)], EYES)
    for x, y in ((15, 33), (28, 21), (25, 36)): s.fill(s.oval(x, y, 1, 1), WHITE[0])


def beast(s, tones, ears, belly, tail=None, eye=None):
    """A small sitting animal; ears: points of the right one from the middle of the head."""
    if tail: tail()
    b = s.blob([(22, 23), (30, 27), (32, 37), (27, 42), (17, 42), (12, 37), (14, 27)]); s.part(b, tones[0], (s.lit(b, 3, 2), tones[1]), (s.oval(22, 37, 5, 6), belly))
    for d in (1, -1): e = s.blob([(22 + d * p[0], p[1], *p[2:]) for p in ears]); s.part(e, tones[1] if d > 0 else tones[0])
    h = s.blob([(22, 7), (32, 9), (37, 18), (32, 26), (22, 29), (12, 26), (7, 18), (12, 9)]); s.part(h, tones[0], (s.lit(h, 4, 4), tones[1])); eyes(s, 22, 18, 7, 1.4) if eye is None else eye(h); return h


def fox(s):
    def tail(): t = s.blob([(30, 38), (38, 34), (41, 24), (36, 17), (32, 24), (30, 32)]); s.part(t, ORANGE[0], (s.lit(t, 2, 0), ORANGE[1]), (s.rect(30, 14, 14, 9), WHITE[1]))
    h = beast(s, ORANGE, [(5, 9), (13, 1, 1), (15, 14)], WHITE[1], tail); s.fill(s.blob([(8, 20), (15, 20), (22, 26), (29, 20), (36, 20), (30, 27), (22, 30), (14, 27)]) & h, WHITE[1]); eyes(s, 22, 17, 7, 1.4); s.fill(s.oval(22, 23, 1.8, 1.3), EYES)


def owl(s):
    m = s.blob([(9, 5, 1), (16, 8), (28, 8), (35, 5, 1), (38, 20), (35, 35), (22, 42), (9, 35), (6, 20)]); s.part(m, VIOLET[0], (s.lit(m, 4, 3), VIOLET[1])); s.fill(s.blob([(14, 26), (30, 26), (31, 36), (22, 41), (13, 36)]), WOOD[0])
    for y in (30, 34): s.ink([(16, y), (19, y + 2), (22, y), (25, y + 2), (28, y)], WOOD[2], smooth=False)
    for x in (14.500, 29.500): s.part(s.oval(x, 18, 6.5, 6.5), WHITE[1]); s.fill(s.oval(x + (1 if x < 22 else -1), 18, 2.6, 3), EYES); s.fill(s.oval(x - .5, 16.500, .9, .9), WHITE[0])
    s.part(s.poly([(19.500, 21), (24.500, 21), (22, 27)]), GOLD[1])


def tanuki(s):
    def tail(): t = s.blob([(30, 38), (39, 37), (42, 28), (36, 24), (30, 31)]); s.part(t, WOOD[2], (s.tube([(34, 24), (40, 34)], 2, 2), WOOD[4]))
    h = beast(s, WOOD[2:], [(7, 9), (12, 3), (16, 8), (14, 14)], WOOD[0], tail); s.fill((s.blob([(8, 17), (14, 13), (20, 17), (18, 22), (11, 23)]) | s.blob([(36, 17), (30, 13), (24, 17), (26, 22), (33, 23)])) & h, WOOD[4]); s.fill(s.oval(22, 24, 6, 4.5) & h, WOOD[0])
    for x in (15, 29): s.fill(s.oval(x, 18, 2, 2.3), WHITE[0]); s.fill(s.oval(x, 18.500, 1.1, 1.4), EYES)
    s.fill(s.oval(22, 22, 2, 1.4), EYES); s.part(s.blob([(20, 8), (24, 2), (31, 3), (28, 8), (22, 9)]), LEAF[1])


def bat(s):
    for d in (-1, 1): w = s.poly([(22 + d * 7, 18), (22 + d * 15, 8), (22 + d * 21, 10), (22 + d * 18, 17), (22 + d * 20, 25), (22 + d * 14, 23), (22 + d * 12, 30), (22 + d * 6, 26)]); s.part(w, VIOLET[1] if d < 0 else VIOLET[2])
    for d in (-1, 1): s.part(s.poly([(22 + d * 2, 10), (22 + d * 8, 2), (22 + d * 10, 13)]), VIOLET[1])
    m = s.blob([(22, 8), (31, 11), (33, 21), (29, 33), (22, 37), (15, 33), (11, 21), (13, 11)]); s.part(m, VIOLET[0], (s.lit(m, 4, 3), VIOLET[1])); eyes(s, 22, 18, 5, 1.5); s.ink([(18, 24), (22, 26), (26, 24)], EYES); s.fill(s.poly([(18, 24.500), (20.500, 25), (19, 28)]) | s.poly([(23.500, 25), (26, 24.500), (25, 28)]), WHITE[0])


def hedgehog(s):
    m = s.poly([(4, 33), (1, 27), (6, 25), (3, 18), (9, 18), (9, 11), (15, 13), (18, 6), (22, 11), (28, 6), (30, 13), (36, 12), (35, 19), (41, 21), (37, 27), (41, 33), (36, 38), (10, 38)]); s.part(m, WOOD[3], (s.lit(m, 4, 4), WOOD[4]))
    for a, b in (((14, 17), (16, 21)), ((22, 14), (22, 19)), ((30, 17), (28, 21)), ((9, 26), (13, 28))): s.ink([a, b], WOOD[2], smooth=False)
    f = s.blob([(14, 40), (13, 29), (22, 24), (31, 27), (38, 34), (32, 40)]); s.part(f, WOOD[0], (s.lit(f, 2, 3), WOOD[1])); eyes(s, 23, 32, 4.5, 1.2); s.fill(s.oval(37, 34, 2.2, 1.8), EYES); s.fill(s.rect(15, 39, 5, 2) | s.rect(26, 39, 5, 2), WOOD[2])


def black_cat(s):
    B = [rgb("4a4a5e"), rgb("33334a")]
    def tail(): t = s.tube([(30, 38), (39, 36), (38, 25), (41, 20)], 2.4, 2); s.part(t, B[1], pen=BLACK)
    h = beast(s, B, [(5, 9), (12, 1, 1), (15, 14)], B[0], tail, lambda h: None)
    for x in (14.500, 29.500): s.fill(s.oval(x, 18, 3.4, 3), GOLD[0]); s.fill(s.oval(x, 18, 1, 2.8), EYES)
    s.fill(s.poly([(20.500, 22), (23.500, 22), (22, 24)]), PINK[0]); c = s.rect(14, 26.500, 16, 3); s.part(c & (s.px[..., 3] > 0), RED[1]); s.part(s.oval(22, 30, 2.4, 2.4), GOLD[1])


def radio(s):
    s.part(s.tube([(32, 12), (39, 1)], .8, .8), STEEL[1]); s.part(s.poly([(10, 12), (12, 6), (28, 6), (30, 12)]) & ~s.poly([(13, 12), (14, 8), (26, 8), (27, 12)]), DARK[2]); m = s.rect(3, 12, 38, 25); s.part(m, ORANGE[1], (s.rect(3, 32, 38, 6), ORANGE[2]), (s.rect(4, 13, 36, 2), ORANGE[0])); g = s.oval(14, 24, 8, 8); s.part(g, WOOD[4])
    for i in range(3): s.ink([(8.500, 20.500 + i * 3.5), (19.500, 20.500 + i * 3.5)], WOOD[2], inside=g, smooth=False)
    s.part(s.rect(25, 17, 13, 7), WOOD[0]); s.fill(s.rect(30, 17, 1.2, 7), RED[1])
    for x in (27.500, 35): s.part(s.oval(x, 30, 2.6, 2.6), WHITE[1])
    s.fill(s.rect(8, 38, 5, 2) | s.rect(31, 38, 5, 2), PEN)


def game_pad(s):
    m = s.blob([(9, 10), (22, 12), (35, 10), (41, 18), (42, 32), (36, 36), (29, 29), (15, 29), (8, 36), (2, 32), (3, 18)]); s.part(m, NAVY[0], (s.lit(m, 3, 4), NAVY[1]), (s.lit(m, -2, -2), rgb("6a7ba8"))); s.part(s.rect(11, 15, 4, 11) | s.rect(7.500, 18.500, 11, 4), WHITE[1])
    for x, y, c in ((31, 16, LEAF[0]), (35, 20.500, RED[1]), (31, 25, BLUE[0]), (27, 20.500, GOLD[1])): s.part(s.oval(x, y, 2.3, 2.3), c)
    s.fill(s.rect(20, 17, 4, 1.500), NAVY[2])


def robot(s):
    s.ink([(22, 2), (22, 9)], smooth=False); s.part(s.oval(22, 4, 2.4, 2.4), GOLD[0]); b = s.rect(12, 28, 20, 11); s.part(b, STEEL[1], (s.rect(25, 28, 8, 12), STEEL[2])); s.part(s.rect(17, 31, 10, 5), DARK[2], (s.rect(18, 32.500, 2, 2), LEAF[0]), (s.rect(22, 32.500, 2, 2), RED[1])); m = s.rect(6, 9, 32, 18); s.part(m, STEEL[1], (s.rect(30, 9, 9, 18), STEEL[2]), (s.rect(7, 10, 30, 2), STEEL[0]))
    v = s.rect(10, 13, 24, 10); s.part(v, DARK[4]); [s.fill(s.oval(x, 17.500, 2.2, 2.2), TEAL[0]) for x in (16, 28)]; s.ink([(19, 20.500), (22, 21.500), (25, 20.500)], TEAL[0]); s.part(s.rect(2, 14, 4, 8), DARK[1]); s.part(s.rect(38, 14, 4, 8), DARK[1]); s.fill(s.rect(14, 40, 6, 2) | s.rect(24, 40, 6, 2), PEN)


def camera(s):
    s.part(s.poly([(14, 13), (17, 7), (27, 7), (30, 13)]), DARK[2]); s.part(s.rect(33, 9, 5, 4), STEEL[1]); m = s.rect(3, 13, 38, 24); s.part(m, DARK[1], (s.rect(3, 32, 38, 6), DARK[2])); s.fill(s.rect(4, 13, 36, 5), WHITE[2]); s.ink([(3, 18), (40.900, 18)], smooth=False)
    s.part(s.oval(22, 26, 10, 10), STEEL[1], (s.lit(s.oval(22, 26, 10, 10), 3, 3), STEEL[2])); s.part(s.oval(22, 26, 6.8, 6.8), NAVY[2], (s.oval(23, 27, 4, 4), BLUE[2])); s.fill(s.oval(19.500, 23.500, 1.6, 1.6), WHITE[0]); s.part(s.rect(6, 21, 5, 3), RED[1])


def alarm(s):
    for d in (-1, 1): s.part(s.tube([(22 + d * 9, 33), (22 + d * 13, 40)], 1.6, 1.6), DARK[2]); q = s.oval(22 + d * 11, 9, 6, 5, d * 35); s.part(q, GOLD[1], (s.lit(q, 2, 2), GOLD[2]))
    s.part(s.rect(20, 3, 4, 6), STEEL[1]); m = s.oval(22, 24, 15, 15); s.part(m, RED[1], (s.lit(m, 4, 4), RED[2]), (s.lit(m, -2, -2), RED[0])); s.part(s.oval(22, 24, 10.500, 10.500), WHITE[1], (s.lit(s.oval(22, 24, 10.500, 10.500), 2, 2), WHITE[2]))
    for x, y in ((22, 15.500), (22, 32), (13.700, 24), (30, 24)): s.fill(s.oval(x, y, .9, .9), DARK[2])
    s.ink([(22, 24), (22, 18)], BLACK, smooth=False); s.ink([(22, 24), (26, 27)], BLACK, smooth=False); s.fill(s.oval(22.300, 24.300, 1.3, 1.3), RED[1])


def television(s):
    s.ink([(20, 11), (12, 2)], smooth=False); s.ink([(23, 11), (32, 1)], smooth=False); m = s.blob([(4, 12, 1), (40, 12, 1), (41, 14), (41, 35), (40, 37, 1), (4, 37, 1), (3, 35), (3, 14)], .4); s.part(m, WOOD[2], (s.rect(3, 33, 40, 5), WOOD[3]), (s.rect(5, 12.500, 34, 1.500), WOOD[1])); v = s.blob([(7, 16), (17, 15), (28, 16), (29, 24), (28, 32), (17, 33), (7, 32), (6, 24)]); s.part(v, SKY[1], (s.poly([(10, 14), (17, 14), (9, 34), (2, 34)]), SKY[0]), (s.lit(v, 3, 3), SKY[2]))
    for y, c in ((19, RED[1]), (26, GOLD[0])): s.part(s.oval(35, y, 2.6, 2.6), c)
    s.ink([(33, 31), (37.900, 31)], WOOD[4], smooth=False); s.part(s.rect(9, 38, 4, 3), WOOD[4]); s.part(s.rect(31, 38, 4, 3), WOOD[4])


def sun(s, face=True, x=22, y=22, r=11, rays=range(8)):
    for i in rays: a = i * 45; q = lambda l, w: (x + np.sin(np.radians(a + w)) * l, y - np.cos(np.radians(a + w)) * l); s.part(s.poly([q(r + 2.500, -13), q(r + 2.500, 13), q(r + (9 if i % 2 == 0 else 7), 0)]), GOLD[1])
    m = s.oval(x, y, r, r); s.part(m, GOLD[0], (s.lit(m, 3, 3), GOLD[1])); s.fill(s.oval(x - r * .4, y - r * .45, r * .2, r * .16), WHITE[0])
    if face: eyes(s, x, y - 1, 4.500); s.ink([(x - 3, y + 3.500), (x, y + 5), (x + 3, y + 3.500)], EYES)


def moon(s, face=True, x=22, y=22, r=18):
    m = s.oval(x, y, r, r) & ~s.oval(x + r * .62, y - r * .28, r * .86, r * .86); s.part(m, GOLD[0], (s.lit(m, r * .14, r * .16), GOLD[1])); [s.fill(s.oval(x + r * a, y + r * b, r * c, r * c), GOLD[1]) for a, b, c in ((-.66, -.05, .1), (-.42, .58, .12))]
    if face: s.ink([(x - 13, y + 2), (x - 11, y + 3.500), (x - 9, y + 2)], EYES); s.fill(s.oval(x - 5, y + 9, 1.4, 1), RED[0])
    for a, b, q in ((.42, -.3, 5), (.75, .25, 3.500)): s.part(s.poly(star5(x + r * a, y + r * b, q * r / 18, .45)), WHITE[0]) if r > 12 else None


def cloud(s, x=22, y=20, k=1.0, tones=(WHITE[0], WHITE[1], WHITE[2]), face=False, pen=None):
    q = lambda pts: [(x + a * k, y + b * k) for a, b in pts]; m = s.blob(q([(-17, 7), (-19, 1), (-14, -5), (-9, -5), (-6, -12), (3, -14), (10, -9), (12, -5), (18, -3), (19, 4), (15, 8), (0, 9)])); s.part(m, tones[0], (s.lit(m, 3 * k, 4 * k) & (s.Y > y - k), tones[2]), pen=pen)
    if face: eyes(s, x, y - 1, 6); s.ink([(x - 2, y + 2.500), (x, y + 3.500), (x + 2, y + 2.500)], EYES)
    return m


def drops(s, pts, l=5, c=BLUE):
    for x, y in pts: m = s.blob([(x + 1.500, y, 1), (x + 1.800, y + l * .7), (x, y + l), (x - 1.500, y + l * .7)]); s.part(m, c[0], (s.lit(m, 1, 1), c[1]))


def flash(s, x, y, k=1.0):
    q = [(x + a * k, y + b * k) for a, b in ((3, 0), (-5, 12), (0, 12), (-3, 22), (8, 8), (2, 8), (7, 0))]; m = s.poly(q); s.part(m, GOLD[0], (s.lit(m, 1.500, 1), GOLD[1]))


def raincloud(s): drops(s, ((12, 29), (22, 33), (32, 29)), 7); cloud(s, 22, 18, 1.0, (WHITE[1], WHITE[2], WHITE[3]), True)
def thunder(s): flash(s, 19, 20, .95); cloud(s, 22, 16, 1.0, (DARK[0], DARK[1], DARK[2])); [s.fill(s.oval(x, 15, 1.6, 2), GOLD[0]) for x in (16, 28)]


def rainbow(s):
    o = s.oval(22, 32, 20, 25) & ~s.oval(22, 32, 8, 11) & s.rect(0, 0, 44, 32); s.part(o, RED[1])
    for i, c in enumerate((GOLD[1], LEAF[0], BLUE[0])): s.fill(s.oval(22, 32, 17 - i * 3, 21.500 - i * 3.500) & o, c)
    for x in (9, 35): cloud(s, x, 33, .48)


def lucky_star(s): star(s); eyes(s, 22, 22, 4, 1.3); s.ink([(20, 26), (22, 27), (24, 26)], EYES)


# ---- the weather, for every size: k, and the pen stays the same
def weather(kind, night=False):
    def f(s):
        if kind == "sun": (moon(s, False, 22, 22, 17) if night else sun(s, False, 22, 22, 12))
        elif kind == "breeze":
            moon(s, False, 21.500, 15, 11.500) if night else sun(s, False, 26.500, 17.500, 8, (0, 1, 2, 3, 7)); cloud(s, 18, 25, .85)  # the other rays lie behind the cloud
            for l in ([(3, 36), (24, 36), (28, 34), (26, 31.500), (23, 33)], [(13, 41), (33, 41), (38, 39), (36, 36), (33, 38)]): s.fill(s.tube(l, .8, .8), SKY[2] if not night else SKY[1])
        elif kind == "rain": drops(s, ((10, 29), (19, 33), (28, 29), (36, 32)), 7); cloud(s, 22, 18, 1.0, (WHITE[1], WHITE[2], WHITE[3]))
        elif kind == "storm": drops(s, ((8, 28), (34, 29)), 6); flash(s, 20, 22, .95); cloud(s, 22, 17, 1.0, (DARK[0], DARK[1], DARK[2]))
        else:
            cloud(s, 22, 15, .95, (WHITE[1], WHITE[2], WHITE[2]))
            for i, (a, b) in enumerate(((3, 34), (10, 41), (5, 30))): y = 27 + i * 5; m = s.rect(a, y, b - a, 2) | s.rect(a + 1, y - 1, b - a - 2, 4); s.part(m, WHITE[1], (s.rect(a, y + 1, b - a, 3), WHITE[2]))
    return f


# ---- pictures for goals and tasks
CARD, PIGGY = [WOOD[0], WOOD[1], WOOD[2], WOOD[3]], [rgb(c) for c in ("f4bcc4", "e0929f", "b8677d")]


def parcel(s, ox=22, oy=20, w=16, h=15, tape=GOLD[1]):
    at = s.iso(ox, oy); m, l, r = s.box(at, 0, 0, 0, w, w, h, CARD[0], CARD[1], CARD[2]); a, b = w * .38, w * .62; s.fill(s.poly([at(a, 0, h), at(b, 0, h), at(b, w, h), at(b, w, h * .45), at(a, w, h * .45), at(a, w, h)]) & m, tape); s.ink([at(0, w, h), at(w, w, h), at(w, 0, h)], inside=m, smooth=False); s.ink([at(w, w, h), at(w, w, 0)], inside=m, smooth=False)


def stack(s): parcel(s, 12, 28, 10, 9); parcel(s, 32, 28, 10, 9, RED[1]); parcel(s, 22, 14, 11, 11, BLUE[0])


def road(s):
    m = s.poly([(18, 6), (26, 6), (42, 41), (2, 41)]); s.part(s.rect(2, 18, 40, 23), LEAF[1], (s.rect(2, 32, 40, 9), LEAF[2])); s.part(m, DARK[1], (s.poly([(22, 6), (26, 6), (42, 41), (30, 41)]), DARK[2]))
    for a, b, w in ((9, 13, .9), (17, 23, 1.300), (28, 37, 2)): s.fill(s.poly([(22 - w * .8, a), (22 + w * .8, a), (22 + w, b), (22 - w, b)]), WHITE[0])
    s.part(s.rect(33, 13, 2, 14), STEEL[2]); s.part(s.poly([(28, 5), (40, 5), (40, 13), (28, 13)]), BLUE[1], (s.rect(30, 8, 8, 2), WHITE[0]))


def tools(s):
    x, y = 26, 25; w = s.oval(x, y, 11, 11)
    for i in range(8): a = np.radians(i * 45); q = lambda l, d: (x + np.cos(a) * l - np.sin(a) * d, y + np.sin(a) * l + np.cos(a) * d); w |= s.poly([q(8, -4), q(14.500, -3), q(14.500, 3), q(8, 4)])
    w &= ~s.oval(x, y, 4.500, 4.500); s.part(w, STEEL[1], (s.lit(w, 3, 3), STEEL[2])); s.ink([(x + 4.600 * np.cos(t), y + 4.600 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 20)], smooth=False)
    h = s.tube([(6, 38), (17, 20)], 2.600, 2.600) | (s.oval(18.500, 13, 7, 7) & ~s.poly([(17, 13), (20, 2), (27, 5), (22, 14)])); s.part(h, RED[1], (s.lit(h, 1.500, 2), RED[2]))


def nest(s):
    e = s.blob([(22, 3), (30, 10), (34, 22), (28, 32), (16, 32), (10, 22), (14, 10)]); s.part(e, GOLD[0], (s.lit(e, 5, 4), GOLD[1]), (s.oval(17, 13, 2.400, 4, 20), WHITE[0])); m = s.blob([(2, 25), (12, 28), (22, 29), (32, 28), (42, 25), (39, 36), (28, 41), (16, 41), (5, 36)]); s.part(m, WOOD[2], (s.lit(m, 3, 4), WOOD[3]))
    for a, b in (((6, 29), (19, 34)), ((14, 38), (29, 32)), ((25, 38), (38, 29)), ((9, 35), (15, 31)), ((30, 37), (35, 33))): s.ink([a, b], WOOD[4], inside=m, smooth=False)


def pile(s):
    for x, n in ((11, 3), (33, 5), (22, 7)):
        for i in range(n): m = s.oval(x, 38 - i * 4.500, 9.500, 4.500) | s.rect(x - 9.500, 38 - i * 4.500 - 2.500, 19, 2.500) | s.oval(x, 38 - i * 4.500 - 2.500, 9.500, 4.500); s.part(m, GOLD[1], (s.lit(m, 4, 1), GOLD[2])); t = s.oval(x, 38 - i * 4.500 - 2.500, 9, 4); s.fill(t, GOLD[0])
        s.ink([(x - 3, 38 - i * 4.500 - 2.500), (x + 3, 38 - i * 4.500 - 2.500)], GOLD[2], smooth=False)


def chart(s):
    m = s.rect(3, 5, 38, 34); s.part(m, WHITE[1], (s.lit(m, 2, 2), WHITE[2]))
    for i, h in enumerate((8, 13, 10, 18)): q = s.rect(7 + i * 8, 36 - h, 5, h); s.part(q, BLUE[0], (s.rect(10 + i * 8, 36 - h, 3, h), BLUE[1]))
    s.fill(s.tube([(7, 25), (14, 18)], 1, 1) | s.tube([(14, 18), (21, 21)], 1, 1) | s.tube([(21, 21), (33, 10)], 1, 1), RED[1]); s.fill(s.poly([(29, 8), (37, 7), (35, 15)]), RED[1])


def piggy(s):
    t = s.tube([(38, 20), (42, 17), (40, 13)], .9, .9); s.part(t, PIGGY[1])
    for x in (13, 29): s.part(s.rect(x, 31, 6, 9), PIGGY[1], (s.rect(x, 37, 6, 4), PIGGY[2]))
    m = s.blob([(6, 22), (12, 12), (24, 9), (36, 13), (39, 23), (34, 33), (22, 36), (10, 33)]); s.part(m, PIGGY[0], (s.lit(m, 4, 5), PIGGY[1])); e = s.poly([(12, 13), (11, 5), (20, 10)]); s.part(e, PIGGY[1]); n = s.oval(6, 24, 4, 5); s.part(n, PIGGY[1]); s.fill(s.oval(4.800, 24, .8, 1.300) | s.oval(7.500, 24, .8, 1.300), PIGGY[2]); s.fill(s.oval(14, 19, 1.300, 1.700), EYES)
    s.fill(s.rect(22, 11, 9, 2), PEN); c = s.oval(26.500, 6, 5, 5) & s.rect(0, 0, 44, 11.500); s.part(c, GOLD[0], (s.lit(c, 2, 0), GOLD[1])); s.ink([(26.500, 4), (26.500, 8)], GOLD[2], smooth=False)


def paper(s):
    m = s.poly([(8, 3), (29, 3), (36, 10), (36, 41), (8, 41)]); s.part(m, WHITE[1], (s.lit(m, 3, 0), WHITE[2])); s.part(s.poly([(29, 3), (36, 10), (29, 10)]), WHITE[2])
    for y, w in ((11, 14), (16, 22), (21, 22), (26, 18)): s.fill(s.rect(12, y, w, 1.500), WHITE[3])
    r = s.oval(27, 32, 8, 8) & ~s.oval(27, 32, 6, 6); s.fill(r | s.tube([(23, 32), (26, 35), (31, 28)], 1.100, 1.100), LEAF[1])


def sprout_pot(s):
    s.part(s.tube([(22, 26), (22, 14)], 1.200, 1.200), LEAF[1]); blade(s, (22, 16), (6, 6), 6, LEAF); blade(s, (22, 15), (38, 4), 6, LEAF); m = s.poly([(9, 28), (35, 28), (31, 41), (13, 41)]); s.part(m, CLAY[0], (s.poly([(25, 28), (35, 28), (31, 41), (25, 41)]), CLAY[1])); r = s.rect(7, 23, 30, 6); s.part(r, CLAY[0], (s.rect(26, 23, 12, 6), CLAY[1])); s.fill(s.rect(10, 23, 24, 1.500), EARTH[0])


def can(s):
    s.part(s.tube([(30, 14), (41, 16), (40, 28), (31, 32)], 1.500, 1.500), BLUE[1]); t = s.poly([(14, 24), (14, 30), (4, 16), (7, 13)]); s.part(t, BLUE[0], (s.lit(t, 0, 2), BLUE[1])); s.part(s.poly([(1, 17), (8, 9), (10, 12), (4, 19)]), STEEL[1]); m = s.poly([(13, 14), (32, 14), (34, 39), (11, 39)]); s.part(m, BLUE[0], (s.poly([(26, 14), (32, 14), (34, 39), (26, 39)]), BLUE[1])); o = s.oval(22.500, 13.500, 9.500, 3.500); s.part(o, BLUE[2]); drops(s, ((3, 22), (7, 26)), 5)


def rosette(s):
    for d in (-1, 1): r = s.poly([(22 - d * 2, 24), (22 + d * 6, 22), (22 + d * 12, 40), (22 + d * 7, 38), (22 + d * 4, 42)]); s.part(r, RED[1] if d < 0 else RED[2])
    w = s.poly([(22 + (15 if i % 2 else 12.500) * np.sin(i * np.pi / 12), 17 - (15 if i % 2 else 12.500) * np.cos(i * np.pi / 12)) for i in range(24)]); s.part(w, RED[1], (s.lit(w, 4, 4), RED[2])); c = s.oval(22, 17, 9, 9); s.part(c, WHITE[1], (s.lit(c, 2, 2), WHITE[2])); m = s.poly(star5(22, 17.500, 7.500, .5)); s.fill(m, GOLD[1])


def salad(s):
    for a, b, w in (((14, 24), (8, 8), 6), ((22, 22), (20, 4), 6), ((30, 24), (36, 9), 6)): blade(s, a, b, w, LEAF)
    for x, y in ((16, 17), (29, 18)): m = s.oval(x, y, 6, 6); s.part(m, RED[1], (s.lit(m, 2, 2), RED[2]), (s.oval(x - 2, y - 2, 1.300, 1.300), RED[0]))
    m = s.blob([(3, 21, 1), (41, 21, 1), (37, 32), (29, 38), (15, 38), (7, 32)]); s.part(m, WOOD[1], (s.lit(m, 4, 4), WOOD[2]), (s.rect(3, 21, 38, 3), WOOD[0])); s.part(s.rect(15, 38, 14, 3), WOOD[2])


def bowl(s):
    for x, y in ((12, 17), (19, 14), (26, 14), (32, 17), (22, 18), (15, 20), (29, 20)): m = s.oval(x, y, 4, 3.300); s.part(m, WOOD[3], (s.lit(m, 1.500, 1.500), WOOD[4]))
    m = s.poly([(6, 21), (38, 21), (42, 37), (2, 37)]); s.part(m, BLUE[0], (s.poly([(28, 21), (38, 21), (42, 37), (30, 37)]), BLUE[1])); s.fill(s.oval(22, 31, 4, 3) | s.oval(16.500, 27, 1.700, 1.900) | s.oval(20.300, 25, 1.700, 1.900) | s.oval(24.200, 25, 1.700, 1.900) | s.oval(28, 27, 1.700, 1.900), WHITE[1])


def tabby(s, glad=False):
    for d in (-1, 1): e = s.blob([(22 + d * 5, 13), (22 + d * 15, 2, 1), (22 + d * 18, 22)]); s.part(e, HAIR[0] if d < 0 else HAIR[1]); s.fill(s.poly([(22 + d * 9, 12), (22 + d * 14, 6), (22 + d * 15, 15)]), PINK[0])
    m = s.blob([(22, 9), (34, 12), (40, 23), (35, 34), (22, 38), (9, 34), (4, 23), (10, 12)]); s.part(m, HAIR[0], (s.lit(m, 4, 5), HAIR[1])); s.fill(s.blob([(22, 24), (31, 27), (30, 34), (22, 37), (14, 34), (13, 27)]) & m, WHITE[1])
    for x in (17, 22, 27): s.fill(s.rect(x - 1, 9, 2, 7 if x == 22 else 5) & m, HAIR[1])
    if glad:
        for d in (-1, 1): s.ink([(22 + d * 6, 23), (22 + d * 9, 20), (22 + d * 12, 23)], EYES)
    else:
        for x in (13, 31): s.fill(s.oval(x, 22, 3, 3.400), LEAF[0]); s.fill(s.oval(x, 22, 1.200, 3), EYES); s.fill(s.oval(x - 1, 20.500, .7, .7), WHITE[0])
    s.fill(s.poly([(20, 27), (24, 27), (22, 29.500)]), CLAY[0]); s.ink([(18, 31), (20, 32), (22, 30), (24, 32), (26, 31)], EYES)
    for d in (-1, 1): [s.ink([(22 + d * 13, 28 + q), (22 + d * 20, 27 + q * 2)], PEN, smooth=False) for q in (0, 3)]


def friend(s):
    tabby(s, True); h = s.blob([(35, 29, 1), (38, 25), (43, 27), (42, 34), (35, 41, 1), (28, 34), (27, 27), (32, 25)]); s.part(h, RED[1], (s.lit(h, 2, 2), RED[2])); s.fill(s.oval(31, 29, 1.200, 1.600), WHITE[0])


def paw(s):
    for x, y, a in ((8, 17, -20), (17, 8, -8), (28, 8, 8), (36, 17, 20)): m = s.oval(x, y, 4.500, 6, a); s.part(m, HAIR[0], (s.oval(x, y + 1, 2.400, 3.500, a), PINK[0]))
    m = s.blob([(22, 19), (32, 26), (36, 35), (28, 40), (22, 38), (16, 40), (8, 35), (12, 26)]); s.part(m, HAIR[0], (s.lit(m, 3, 3), HAIR[1])); s.fill(s.blob([(22, 25), (28, 30), (30, 35), (22, 35), (14, 35), (16, 30)]), PINK[0])


def crates(s):
    for x, y, w, c in ((7, 31, 30, 0), (10, 21, 27, 1), (6, 11, 25, 0), (13, 2, 20, 1)): m = s.rect(x, y, w, 9); s.part(m, CARD[c], (s.rect(x, y + 6, w, 3), CARD[c + 1]), (s.rect(x + w / 2 - 2, y, 4, 9), (GOLD[1], RED[1])[c]))


def skyscraper(s):
    a, b = s.rect(4, 20, 13, 21), s.rect(28, 14, 12, 27); s.part(a, DARK[1], (s.rect(11, 20, 7, 21), DARK[2])); s.part(b, DARK[1], (s.rect(35, 14, 7, 27), DARK[2])); m = s.rect(13, 7, 17, 34); s.part(m, BLUE[1], (s.rect(23, 7, 8, 34), BLUE[2])); s.ink([(21, 6), (21, 1)], smooth=False)
    for y in range(10, 38, 5): [s.fill(s.rect(x, y, 3, 2.500), GOLD[0] if (x * y) % 7 < 5 else NAVY[2]) for x in (15, 19.500, 24.500)]
    for y in range(18, 38, 6): s.fill(s.rect(33, y, 2, 2), GOLD[0]); s.fill(s.rect(7, y + 5, 2, 2), GOLD[0] if y < 34 else DARK[2])


def coin(s, tones=GOLD):
    m = s.oval(22, 22, 18, 18); s.part(m, tones[1], (s.lit(m, 5, 5), tones[2]), (s.lit(m, -2, -2), tones[0])); i = s.oval(22, 22, 13, 13); s.fill(grown(i) & ~i, tones[2]); d = s.poly([(22, 12), (28, 22), (22, 32), (16, 22)]); s.fill(d, tones[0]); s.fill(s.lit(d, 2, 3), tones[1])


def medal(s):
    for a, b, c in (((8, 2), (17, 2), RED), ((27, 2), (36, 2), BLUE)): q = s.poly([a, b, (27 if a[0] < 20 else 25, 22), (19 if a[0] < 20 else 17, 22)]); s.part(q, c[1])
    m = s.oval(22, 29, 12, 12); s.part(m, GOLD[1], (s.lit(m, 4, 4), GOLD[2]), (s.lit(m, -2, -2), GOLD[0])); s.fill(s.poly(star5(22, 29.500, 7.500, .48)), GOLD[0])


def capsule(s, c=PINK):
    m = s.oval(22, 22, 18, 18); t = np.radians(14); up = m & ((s.X - 22) * np.sin(t) + (s.Y - 22) * np.cos(t) < 0); s.part(m, c[1], (s.lit(m, 5, 5), c[2])); s.fill(up, SKY[0]); s.fill(s.lit(m, 5, 5) & up, SKY[1]); s.fill(s.oval(14, 13, 2.500, 4, 40), WHITE[0]); s.ink([(4, 26.500), (40, 17.500)], inside=m, smooth=False)


def shelf(s):
    for y in (20, 40): s.part(s.rect(2, y, 40, 3), WOOD[2], (s.rect(2, y + 1.500, 40, 2), WOOD[3]))
    for x, y, f, c in ((9, 19, 0, ORANGE), (22, 19, 1, VIOLET), (35, 19, 0, LEAF), (9, 39, 1, BLUE), (22, 39, 0, RED), (35, 39, 1, GOLD)):
        b = s.blob([(x, y - 9), (x + 4.500, y - 4), (x + 4, y), (x - 4, y), (x - 4.500, y - 4)]); s.part(b, c[1]); h = s.oval(x, y - 10, 5, 4.500); [s.part(s.poly([(x + d * 1.500, y - 13), (x + d * 5, y - 18), (x + d * 5, y - 10)]), c[1]) for d in (-1, 1)] if f else None; s.part(h, c[0]); s.fill(s.oval(x - 2, y - 10, .8, 1) | s.oval(x + 2, y - 10, .8, 1), EYES)


def page(s, head, marks):
    m = s.rect(5, 7, 34, 33); s.part(m, WHITE[1], (s.lit(m, 3, 3), WHITE[2])); s.part(s.rect(5, 7, 34, 9), head[1], (s.rect(30, 7, 10, 9), head[2])); [s.part(s.rect(x, 3, 3, 8), STEEL[1]) for x in (12, 29)]
    for i in range(12): x, y = 9 + i % 4 * 7.500, 20 + i // 4 * 6.500; s.fill(s.rect(x, y, 4, 4), head[1] if i < marks else WHITE[3])


def week(s): page(s, RED, 7)
def month(s): page(s, BLUE, 12); m = s.oval(33, 33, 9, 9); s.part(m, NAVY[1]); q = s.oval(32, 33, 6, 6) & ~s.oval(35.500, 31, 5, 5); s.fill(q, GOLD[0])


def shoe(s):
    m = s.blob([(5, 14, 1), (17, 12, 1), (20, 19), (29, 24), (40, 27), (42, 34, 1), (4, 34, 1)], .8); s.part(m, WHITE[1], (s.lit(m, 3, 5), WHITE[2])); s.part(s.blob([(33, 25), (40, 27), (42, 34, 1), (32, 34, 1)], .8), RED[1]); s.part(s.rect(3, 34, 39, 5), DARK[2], (s.rect(3, 34, 39, 2), WHITE[3])); s.fill(s.poly([(5, 14), (11, 13.500), (11, 24), (5, 25)]) & m, RED[1])
    for i in range(3): s.ink([(17 + i * 4, 21 + i * 2.300), (21.500 + i * 4, 17.500 + i * 2.300)], inside=None, smooth=False)


def umbrella(s):
    s.part(s.tube([(22, 6), (22, 36), (26, 40), (30, 36)], 1.100, 1.100), WOOD[2]); m = s.blob([(22, 4), (33, 7), (41, 17), (42, 24, 1), (35.500, 20.500), (29, 24, 1), (22, 20.500), (15, 24, 1), (8.500, 20.500), (2, 24, 1), (3, 17), (11, 7)]); s.part(m, RED[1], (s.poly([(22, 4), (29, 24), (15, 24)]), WHITE[1]), (s.poly([(22, 4), (44, 8), (43, 24), (29, 24)]), RED[2]), (s.poly([(22, 4), (2, 10), (2, 24), (8, 24)]), RED[0]))


def stamp(s):
    p = s.poly([(3, 29), (41, 29), (41, 41), (3, 41)]); s.part(p, WHITE[1], (s.lit(p, 2, 2), WHITE[2])); h = s.blob([(31, 33, 1), (34, 31), (38, 32), (37, 36), (31, 40, 1), (25, 36), (24, 32), (28, 31)]); s.fill(h, RED[1]); b = s.poly([(6, 24), (24, 24), (24, 32), (6, 32)]); s.part(b, WOOD[2], (s.rect(17, 24, 8, 8), WOOD[3])); s.part(s.rect(6, 32, 18, 2.500), RED[1]); k = s.blob([(15, 3), (20, 7), (18, 13), (17, 24, 1), (13, 24, 1), (12, 13), (10, 7)]); s.part(k, WOOD[1], (s.lit(k, 2, 2), WOOD[2]))


def book(s):
    c = s.poly([(1, 11), (22, 15), (43, 11), (43, 37), (22, 41), (1, 37)]); s.part(c, RED[2]); l, r = s.blob([(3, 8, 1), (13, 8), (22, 13, 1), (22, 38, 1), (13, 34), (3, 34, 1)], .8), s.blob([(41, 8, 1), (31, 8), (22, 13, 1), (22, 38, 1), (31, 34), (41, 34, 1)], .8); s.part(l, WHITE[1], (s.rect(18, 8, 4, 30), WHITE[2])); s.part(r, WHITE[1], (s.lit(r, 2, 0), WHITE[2]))
    for i in range(4): s.ink([(6, 14 + i * 5), (18, 16.500 + i * 5)], WHITE[3], smooth=False); s.ink([(26, 16.500 + i * 5), (38, 14 + i * 5)], WHITE[3], smooth=False)


def lantern(s):
    s.ink([(22, 0), (22, 5)], smooth=False); m = s.blob([(22, 7), (33, 9), (39, 20), (33, 31), (22, 33), (11, 31), (5, 20), (11, 9)]); s.part(m, RED[1], (s.lit(m, 4, 4), RED[2]), (s.oval(20, 19, 9, 8), ORANGE[0]), (s.oval(19, 18, 5, 4.500), GOLD[0])); s.part(s.rect(14, 4, 16, 4), DARK[2]); s.part(s.rect(14, 32, 16, 4), DARK[2]); s.part(s.rect(20.500, 36, 3, 7), GOLD[1])
    for x in (13, 31): s.ink([(x, 10), (x + (x - 22) * .3, 20), (x, 30)], RED[3], inside=m)


def dumbbell(s):
    s.part(s.rect(10, 20, 24, 4), STEEL[1], (s.rect(10, 22, 24, 2), STEEL[2]))
    for x, h in ((3, 7), (35, 7), (8, 11), (30, 11)): m = s.rect(x, 22 - h, 6, 2 * h); s.part(m, DARK[1], (s.rect(x + 4, 22 - h, 3, 2 * h), DARK[2]), (s.rect(x + 1, 23 - h, 1, 2 * h - 2), DARK[0]))


def ficus(s):
    for a, b, w in (((22, 28), (5, 22), 5), ((22, 28), (39, 21), 5), ((22, 26), (9, 9), 5.500), ((22, 26), (35, 8), 5.500), ((22, 26), (22, 2), 5.500)): blade(s, a, b, w, LEAF if a[1] == 26 else LEAF[1:])
    m = s.poly([(12, 28), (32, 28), (29, 41), (15, 41)]); s.part(m, WHITE[1], (s.poly([(24, 28), (32, 28), (29, 41), (24, 41)]), WHITE[2]))


def ticket(s):
    q = lambda pts: [(22 + (x - 22) * .97 + (y - 22) * .2, 22 + (y - 22) * .97 - (x - 22) * .2) for x, y in pts]; m = s.poly(q([(2, 9), (42, 9), (42, 35), (2, 35)])); s.part(m, WOOD[0], (s.poly(q([(2, 9), (42, 9), (42, 16), (2, 16)])), RED[1]))
    for i in range(3): p = s.poly(q([(5 + i * 12, 19), (15 + i * 12, 19), (15 + i * 12, 31), (5 + i * 12, 31)])); s.part(p, WHITE[2] if i != 1 else WHITE[0], (s.lit(p, 3, 3), WHITE[3] if i != 1 else WHITE[1]))
    x, y = q([(22, 25)])[0]; [s.fill(s.oval(x + a, y + b, 2.200, 2.200), LEAF[1]) for a, b in ((-1.800, -1.800), (1.800, -1.800), (-1.800, 1.800), (1.800, 1.800))]


def record(s):
    m = s.oval(22, 22, 19, 19); s.part(m, DARK[4], (s.oval(22, 22, 15.500, 15.500) & ~s.oval(22, 22, 14.500, 14.500), DARK[2]), (s.oval(22, 22, 12, 12) & ~s.oval(22, 22, 11, 11), DARK[2])); l = s.poly([(22, 22), (4, 8), (12, 1)]) | s.poly([(22, 22), (40, 36), (32, 43)]); s.fill(l & s.oval(22, 22, 17.500, 17.500), DARK[1]); c = s.oval(22, 22, 7, 7); s.part(c, RED[1], (s.lit(c, 2, 2), RED[2])); s.fill(s.oval(22, 22, 1.500, 1.500), WHITE[0])


def note(s, c=WHITE):
    m = s.oval(12, 34, 7, 5.500, -20) | s.oval(33, 29, 7, 5.500, -20) | s.rect(16, 9, 3.500, 25) | s.rect(36.500, 4, 3.500, 25) | s.poly([(16, 9), (40, 4), (40, 12), (16, 17)]); s.part(m, c[0], (s.lit(m, 1.500, 1.500), c[2]))


def disk(s):
    m = s.poly([(4, 4), (35, 4), (40, 9), (40, 40), (4, 40)]); s.part(m, BLUE[1], (s.lit(m, 3, 3), BLUE[2]), (s.rect(5, 5, 2, 33), BLUE[0])); s.part(s.rect(13, 4, 18, 12), STEEL[0], (s.rect(24, 6, 4, 8), DARK[2])); s.part(s.rect(9, 22, 26, 18), WHITE[1], (s.rect(29, 22, 7, 18), WHITE[2])); [s.fill(s.rect(12, y, 18, 1.500), WHITE[3]) for y in (26, 30, 34)]


def clipboard(s):
    m = s.rect(7, 5, 30, 36); s.part(m, WOOD[2], (s.lit(m, 2, 2), WOOD[3])); p = s.rect(10, 9, 24, 29); s.part(p, WHITE[1], (s.lit(p, 2, 2), WHITE[2])); s.part(s.rect(15, 2, 14, 7), STEEL[1], (s.rect(23, 2, 7, 7), STEEL[2]))
    for i in range(3): y = 13 + i * 8; s.fill(s.rect(20, y + 2, 11, 1.500), WHITE[3]); s.fill(s.tube([(12.500, y + 2), (14.500, y + 4.500), (18, y - 1)], .9, .9), RED[1]) if i < 2 else s.fill(s.rect(13, y, 4.500, 4.500) & ~s.rect(14, y + 1, 2.500, 2.500), WHITE[4])


def cup(s, c=GOLD):
    for d in (-1, 1): s.part(s.tube([(22 + d * 9, 9), (22 + d * 18, 9), (22 + d * 15, 19), (22 + d * 6, 23)], 1.500, 1.300), c[1] if d < 0 else c[2])
    m = s.blob([(10, 4, 1), (34, 4, 1), (32, 18), (25, 26), (19, 26), (12, 18)], .8); s.part(m, c[1], (s.lit(m, 6, 3), c[2]), (s.poly([(13, 6), (16, 6), (18, 20), (15, 17)]), c[0])); s.part(s.rect(20, 26, 4, 7), c[2]); s.part(s.rect(11, 33, 22, 8), WOOD[3], (s.rect(23, 33, 11, 8), WOOD[4])); s.fill(s.poly(star5(22, 13, 5, .48)), WHITE[0])


def bulb(s):
    m = s.blob([(22, 3), (32, 7), (36, 16), (31, 25), (28, 31, 1), (16, 31, 1), (13, 25), (8, 16), (12, 7)]); s.part(m, GOLD[0], (s.lit(m, 5, 4), GOLD[1]), (s.oval(15, 13, 2.400, 4.500, 25), WHITE[0])); s.ink([(17, 18), (19, 21), (22, 17), (25, 21), (27, 18)], GOLD[3], smooth=False); [s.ink([(x, 21), (x, 30)], GOLD[3], smooth=False) for x in (19.500, 24.500)]; b = s.rect(16, 31, 12, 8); s.part(b, STEEL[1], (s.rect(23, 31, 6, 8), STEEL[2])); s.ink([(16, 35), (28, 34)], inside=b, smooth=False); s.part(s.rect(19, 39, 6, 2.500), DARK[2])


def tag(s):
    m = s.poly([(4, 13), (27, 13), (40, 22), (27, 33), (4, 33)]); s.part(m, WHITE[1], (s.lit(m, 3, 3), WHITE[2])); s.part(s.oval(31, 22.500, 2, 2), PINK[2]); [s.fill(s.rect(8, y, w, 2), WHITE[4]) for y, w in ((18, 15), (22.500, 17), (27, 11))]


def photo(s): camera(s)
def spark_helmet(s): helmet(s); [s.fill(s.poly([(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3), (x, y + r), (x - r * .3, y + r * .3), (x - r, y), (x - r * .3, y - r * .3)]), WHITE[0]) for x, y, r in ((37, 7, 5.500), (5, 8, 4))]


BADGES = dict(ride1=parcel, ride25=bag, far=road, load=stack, whole=spark_helmet, storm=weather("storm"), tuned=tools, rich1=nest, rich2=pile, trade=chart, interest=piggy, loan=paper, crop1=sprout_pot, crop25=can, crop3=rosette, kinds=salad, cat1=bowl, cat2=tabby, cat3=friend, purr=paw,
              tower1=crates, tower2=skyscraper, fox=fox, merge=coin, prize=medal, toy1=capsule, toy6=shelf, toy24=crown, luck=clover, week=week, month=month, walk=shoe, photo=photo, skies=umbrella, card=stamp, read=book)
THINGS = dict(lantern=lantern, dumbbell=dumbbell, ficus=ficus, ticket=ticket, record=record, note=note, disk=disk, clipboard=clipboard, cup=cup, bulb=bulb, tag=tag, pad=game_pad, sky=weather("breeze"), cup0=lambda s: cup(s, BRONZE), cup1=lambda s: cup(s, SILVER))
CROPS = dict(radish=radish, basil=basil, tomato=tomato, chili=chili, berry=berry, rose=rose)
GEAR = dict(bag=bag, prop=propeller, time=battery, magnet=magnet, helmet=helmet, trail=spray)
LUCK = dict(clover=clover, crown=crown, bell=bell, star=lambda s: star(s, [rgb("b5d8f2"), BLUE[0], BLUE[1]]), heart=heart)
FIGURES = [takoyaki, ramen, dango, taiyaki, onigiri, soda, fox, owl, tanuki, bat, hedgehog, black_cat, radio, game_pad, robot, camera, alarm, television, lambda s: sun(s, True, 22, 22, 12), moon, raincloud, thunder, rainbow, lucky_star]
SKIES = ("sun", "breeze", "rain", "storm", "fog")


# ---- small ones: signs in the windows, and what flies about
ASH = [rgb("a5a5b2"), rgb("77778a"), rgb("55556a")]


def drop(s): m = s.blob([(22, 2, 1), (32, 18), (35, 29), (29, 40), (22, 42), (15, 40), (9, 29), (12, 18)]); s.part(m, BLUE[0], (s.lit(m, 7, 5), BLUE[1])); s.fill(s.oval(17, 28, 3, 6, 15), WHITE[0])
def bolt(s, c=GOLD): m = s.poly([(27, 1), (7, 25), (20, 25), (13, 43), (38, 17), (24, 17), (33, 1)]); s.part(m, c[0], (s.lit(m, 5, 4), c[1]))
def tick(s, c=LEAF): m = s.poly([(3, 23), (10, 16), (18, 24), (34, 6), (41, 13), (18, 38)]); s.part(m, c[0], (s.lit(m, 3, 4), c[1]))
def lock(s): h = s.oval(22, 17, 11, 13) & ~s.oval(22, 17, 5.500, 7.500) & s.rect(0, 0, 44, 22); s.part(h, STEEL[1], (s.lit(h, 3, 0), STEEL[2])); m = s.rect(7, 20, 30, 21); s.part(m, GOLD[1], (s.lit(m, 4, 4), GOLD[2])); s.fill(s.oval(22, 28, 3.500, 3.500) | s.rect(20, 28, 4, 8), GOLD[3])
def arrow(s, c=WHITE): m = s.poly([(4, 22), (24, 3), (24, 14), (41, 14), (41, 30), (24, 30), (24, 41)]); s.part(m, c[0], (s.lit(m, 3, 4), c[2]))
def twinkle(s, c=GOLD[0]): m = s.poly([(22, 1), (27, 17), (43, 22), (27, 27), (22, 43), (17, 27), (1, 22), (17, 17)]); s.part(m, WHITE[0], pen=c)
def one_leaf(s): blade(s, (6, 38), (38, 6), 11, LEAF)
def puff(s): m = s.blob([(22, 5), (34, 9), (40, 20), (36, 34), (22, 39), (8, 34), (4, 20), (10, 9)]); s.part(m, WHITE[1], (s.lit(m, 7, 7), WHITE[2]))
def petal(turned): return lambda s: s.part(s.blob([(4, 24, 1), (14, 12), (32, 10), (41, 20), (30, 32), (14, 33)] if turned else [(5, 25, 1), (16, 18), (34, 17), (41, 22), (32, 28), (16, 29)]), rgb("f2c4d4"), (s.rect(0, 24 if turned else 23, 44, 20), rgb("dca3b8")), pen=rgb("b8677d"))


def zed(s): s.rows(6, 8, "kkkkkkkk\nkwwwwwwk\nkkkkwwwk\n..kwwwk.\n.kwwwk..\nkwwwkkkk\nkwwwwwwk\nkkkkkkkk", dict(k=PEN, w=WHITE[0]))


def seal(s):
    """The print of a stamp: a double ring and a heart in red ink, a little of it missing."""
    r = s.oval(22, 22, 21, 21) & ~s.oval(22, 22, 18.4, 18.4) | s.oval(22, 22, 16.6, 16.6) & ~s.oval(22, 22, 15.4, 15.4) | s.blob([(22, 15), (28, 11.5), (33, 16), (31, 23), (22, 32, 1), (13, 23), (11, 16), (16, 11.5)]); r &= ~(s.oval(36, 9, 2.2, 1.2) | s.oval(8, 34, 1.4, 2.4) | s.oval(26, 26, 1.6, .9)); s.fill(r, RED[1])


def chart(s):
    m = s.rect(3, 5, 38, 34); s.part(m, WHITE[0], (s.rect(3, 34, 38, 5), WHITE[1]))
    for x, h in ((9, 9), (18, 15), (27, 22)): s.part(s.rect(x, 34 - h, 7, h), BLUE[1])


def telephone(s):
    m = s.blob([(11, 2, 1), (33, 2, 1), (33, 42, 1), (11, 42, 1)]); s.part(m, DARK[2]); s.part(s.rect(14, 7, 16, 27), SKY[1], pen=False); s.fill(s.rect(20, 37, 4, 2.4), WHITE[2])


def sheet_(s):
    m = s.rect(7, 4, 30, 37); s.part(m, WHITE[0], (s.rect(32, 4, 5, 37), WHITE[1]))
    for y in (12, 20, 28): s.fill(s.rect(17, y, 15, 3.4), GREY[2] if "GREY" in globals() else PEN); s.fill(s.rect(11, y, 3.4, 3.4), RED[1])


def skip(s, d=1):
    X = lambda x: x if d > 0 else 44 - x; [s.part(s.poly([(X(a), 8), (X(a + 15), 22), (X(a), 36)]), WHITE[0]) for a in (3, 18)]; s.part(s.rect(min(X(33), X(39)), 8, 6, 28), WHITE[0])


def eye_(s): m = s.blob([(1, 22, 1), (12, 11), (32, 11), (43, 22, 1), (32, 33), (12, 33)]); s.part(m, WHITE[0]); s.part(s.oval(22, 22, 8, 8), BLUE[0]); s.fill(s.oval(22, 22, 4, 4), PEN)


def house(s):
    s.part(s.rect(9, 20, 26, 20), WHITE[1], (s.rect(9, 34, 26, 6), WHITE[2]), (s.rect(29, 20, 6, 20), WHITE[2])); s.part(s.poly([(2, 22), (22, 3), (42, 22)]), RED[1], (s.poly([(22, 3), (42, 22), (30, 22)]), RED[2])); s.part(s.rect(18, 26, 9, 14), WOOD[3])


def ring(s, x, y, r, w): return s.oval(x, y, r, r) & ~s.oval(x, y, r - w, r - w)
def info(s): m = s.oval(22, 22, 20, 20); s.part(m, BLUE[1], (s.lit(m, 4, 4), BLUE[2])); s.fill(s.rect(19, 19, 6, 14) | s.oval(22, 12, 3.4, 3.4), WHITE[0])
def warn(s): m = s.poly([(22, 2), (43, 41), (1, 41)]); s.part(m, GOLD[1], (s.lit(m, 4, 0), GOLD[2])); s.fill(s.rect(19.5, 15, 5.4, 13) | s.rect(19.5, 31, 5.4, 5), PEN)
def bubble(s): m = s.blob([(4, 6), (40, 6), (42, 20), (38, 31), (22, 32), (10, 42, 1), (11, 31), (3, 26)]); s.part(m, WHITE[0], (s.lit(m, 4, 4), WHITE[2])); [s.fill(s.rect(x, 17, 5, 5), PINK[2]) for x in (11, 20, 29)]
def mute(s): m = s.poly([(3, 15), (12, 15), (24, 4), (24, 40), (12, 29), (3, 29)]); s.part(m, WHITE[0], (s.rect(3, 23, 21, 18), WHITE[2])); x = s.poly([(27, 15), (31, 11), (43, 29), (39, 33)]) | s.poly([(39, 11), (43, 15), (31, 33), (27, 29)]); s.part(x, WHITE[0])
def speaker(s): m = s.poly([(3, 15), (12, 15), (24, 4), (24, 40), (12, 29), (3, 29)]); s.part(m, WHITE[0], (s.rect(3, 23, 21, 18), WHITE[2])); g = s.rect(28, 0, 16, 44) & s.poly([(18, 22), (44, 2), (44, 42)]); s.part(ring(s, 18, 22, 16, 5) & g, WHITE[0]); s.part(ring(s, 18, 22, 25, 5) & g, WHITE[0])
def trash(s): m = s.poly([(8, 13), (36, 13), (33, 42), (11, 42)]); s.part(m, STEEL[0], (s.lit(m, 5, 0), STEEL[1])); [s.fill(s.rect(x, 18, 3, 19), STEEL[3]) for x in (15.5, 21, 26.5)]; s.part(s.rect(16, 2, 12, 6), STEEL[1]); s.part(s.rect(4, 7, 36, 6), STEEL[0], (s.rect(28, 7, 12, 6), STEEL[1]))
def plus(s): s.part(s.rect(16, 3, 12, 38) | s.rect(3, 16, 38, 12), WHITE[0])
def again(s): r = ring(s, 23, 24, 17, 7) & ~s.poly([(23, 24), (0, 4), (0, 30)]); s.part(r | s.poly([(3, 24), (3, 3), (21, 17)]), WHITE[0])
def bag_(s): h = ring(s, 22, 14, 10, 4) & s.rect(0, 0, 44, 15); s.part(h, WHITE[2]); m = s.poly([(6, 14), (38, 14), (41, 42), (3, 42)]); s.part(m, PINK[0], (s.lit(m, 5, 0), PINK[1])); s.fill(s.rect(12, 19, 4, 4) | s.rect(28, 19, 4, 4), PINK[2])
def scene_(s): m = s.rect(3, 5, 38, 34); s.part(m, WHITE[1]); i = s.rect(7, 9, 30, 26); s.fill(i, SKY[1]); s.fill(i & s.poly([(5, 36), (17, 19), (26, 30), (32, 23), (42, 36)]), LEAF[1]); s.fill(s.oval(30, 15, 3.6, 3.6), GOLD[0])
def upright(d):
    P = dict(up=[(22, 4), (41, 24), (30, 24), (30, 41), (14, 41), (14, 24), (3, 24)], down=[(22, 40), (41, 20), (30, 20), (30, 3), (14, 3), (14, 20), (3, 20)], right=[(40, 22), (20, 3), (20, 14), (3, 14), (3, 30), (20, 30), (20, 41)], left=[(4, 22), (24, 3), (24, 14), (41, 14), (41, 30), (24, 30), (24, 41)])[d]
    return lambda s: s.part(s.poly(P), WHITE[0])
def fast(s): [s.part(s.poly([(x, 6), (x + 19, 22), (x, 38)]), WHITE[0]) for x in (22, 4)]
def speed(s): m = s.oval(22, 25, 20, 20) & s.rect(0, 0, 44, 36); s.part(m, WHITE[0], (s.rect(0, 31, 44, 6), WHITE[2])); [s.fill(s.oval(22 + 14 * np.cos(a), 25 - 14 * np.sin(a), 2, 2), PEN) for a in (.1, .8, 1.57, 2.34, 3.04)]; s.fill(s.poly([(20, 27), (31, 13), (25, 29)]) | s.oval(22, 27, 3, 3), RED[1])
def watch(s): s.part(s.rect(18, 0, 8, 6), STEEL[2]); s.part(s.poly([(33, 5), (39, 11), (35, 15), (29, 9)]), STEEL[2]); m = s.oval(22, 25, 18, 18); s.part(m, STEEL[0], (s.lit(m, 4, 4), STEEL[2])); s.fill(s.oval(22, 25, 13.5, 13.5), WHITE[0]); s.fill(s.poly([(20.5, 26), (20.5, 15), (23.5, 15), (23.5, 24), (30, 24), (30, 27), (22, 27)]), PEN)
def news_(s): # an open newspaper: two pages with a fold, a headline across, a picture on the left and lines on the right
    l = s.poly([(2, 9), (22, 13), (22, 40), (2, 36)]); r = s.poly([(42, 9), (22, 13), (22, 40), (42, 36)]); s.part(l | r, WHITE[0], (r, WHITE[2])); s.fill(s.poly([(5, 14), (19, 17), (19, 22), (5, 19)]) | s.poly([(39, 14), (25, 17), (25, 22), (39, 19)]), PEN)
    s.fill(s.poly([(5, 22.500), (19, 25.500), (19, 35), (5, 32)]), RED[1])
    for y in (24, 28.500, 33): s.fill(s.poly([(39, y - .5), (25, y + 2.500), (25, y + 4.500), (39, y + 1.500)]), STEEL[2])


# the firms on the exchange
def can_drink(s):
    m = s.poly([(13, 8), (31, 8), (34, 12), (34, 38), (31, 42), (13, 42), (10, 38), (10, 12)]); s.part(m, RED[1], (s.rect(27, 8, 8, 35), RED[2]), (s.rect(12, 11, 4, 28), RED[0])); s.part(s.poly([(13, 4), (31, 4), (34, 10), (10, 10)]), STEEL[0], (s.rect(26, 3, 9, 8), STEEL[1])); s.part(s.rect(12, 39, 20, 3), STEEL[1])
    s.fill(s.poly([(14, 17), (17, 23), (27, 23), (30, 17), (31, 24), (27, 28), (25, 34), (19, 34), (17, 28), (13, 24)]), GOLD[0]); s.fill(s.rect(18, 27, 2.6, 2.6) | s.rect(24, 27, 2.6, 2.6), PEN)
def shop_bag(s):
    for x in (14, 24): s.part(ring(s, x + 3, 13, 8, 3) & s.rect(0, 0, 44, 14), BLUE[2])
    m = s.poly([(6, 13), (38, 13), (40, 42), (4, 42)]); s.part(m, WHITE[0], (s.rect(33, 12, 9, 31), WHITE[2])); s.fill(s.poly([(22, 36), (13, 27), (13, 22), (17, 20), (22, 24), (27, 20), (31, 22), (31, 27)]), RED[1]); s.fill(m & s.rect(0, 13, 44, 4), LEAF[1])
def dream(s): moon(s, False, 20, 22, 18); m = s.oval(32, 31, 10, 10); s.part(m, GOLD[1], (s.lit(m, 3, 3), GOLD[2])); s.fill(s.poly([(32, 25), (36, 31), (32, 37), (28, 31)]), GOLD[0])
def spring(s):
    m = s.oval(22, 33, 20, 9); s.part(m, STEEL[2], (s.lit(m, 4, 3), STEEL[3])); s.part(s.oval(22, 31, 15, 5.5), SKY[1], (s.oval(19, 30, 8, 2), WHITE[0]))
    for x, top in ((11, 8), (22, 2), (33, 8)): s.part(s.blob([(x + 1, 25, 1), (x - 4, 19), (x + 2, top + 9), (x - 2, top, 1), (x + 5, top + 8), (x, 19), (x + 4, 25, 1)]), WHITE[0])


# what flies through the picture, and the drawings on the phone's tiles
def turning(w):
    def f(s): m = s.oval(22, 22, w, 20); s.part(m, GOLD[1], (s.lit(m, max(1, w * .22), 5), GOLD[2]), (s.lit(m, -max(1, w * .12), -2), GOLD[0])); (s.fill(s.poly([(22, 10), (22 + w * .42, 22), (22, 34), (22 - w * .42, 22)]), GOLD[0]) if w > 8 else None)
    return f
def night_(s): moon(s, False, 21, 23, 18); s.part(s.poly([(36, 2), (38.5, 6.5), (43, 9), (38.5, 11.5), (36, 16), (33.5, 11.5), (29, 9), (33.5, 6.5)]), WHITE[0])
APPS = dict(hints=(bulb, 1.16), stocks=(chart, 1.2), weather=(weather("breeze"), 1.3), tasks=(clipboard, 1.16), bank=(piggy, 1.26), gear=(helmet, 1.2), arcade=(game_pad, 1.28), capsule=(capsule, 1.16), lucky=(ticket, 1.3), trophy=(cup, 1.16), music=(record, 1.2), photo=(camera, 1.24), names=(tag, 1.24), night=(night_, 1.2), pause=(lambda s: [s.part(s.rect(x, 4, 12, 36), WHITE[0], (s.rect(x + 8, 4, 5, 37), WHITE[2])) for x in (7, 25)], 1), log=(book, 1.2))


SMALL = dict(info=info, warn=warn, chat=bubble, sound=speaker, mute=mute, trash=trash, plus=plus, again=again, bag=bag_, picture=scene_, up=upright("up"), down=upright("down"), right=upright("right"), left=upright("left"), fast=fast, speed=speed, watch=watch, news=news_, disk=disk, bulb=bulb, spark=twinkle, bell=bell, camera=camera, home=house, phone=telephone, chart=chart, list=sheet_, star=star, star0=lambda s: star(s, ASH), heart=heart, heart0=lambda s: heart(s, [ASH[1]] * 3), drop=drop, drop0=lambda s: (s.part(s.blob([(22, 2, 1), (32, 18), (35, 29), (29, 40), (22, 42), (15, 40), (9, 29), (12, 18)]), ORANGE[0])), play=lambda s: s.part(s.poly([(9, 3), (38, 22), (9, 41)]), WHITE[0]), pause=lambda s: [s.part(s.rect(x, 4, 11, 36), WHITE[0]) for x in (7, 26)], skip=lambda s: skip(s), back=lambda s: skip(s, -1), eye=eye_, bolt=bolt, tick=tick, lock=lock, arrow=arrow, coin=coin, leaf=one_leaf, note=note, clock=alarm, gift=capsule, cup=cup, medal0=lambda s: cup(s, BRONZE), medal1=lambda s: cup(s, SILVER))
FLYING = dict(coin0=(turning(20), .5), coin1=(turning(13), .5), coin2=(turning(5), .5), heart=(heart, .42), heart1=(lambda s: heart(s, [rgb("f2c4d4"), PINK[0], PINK[1]]), .42), star=(star, .42), spark=(twinkle, .36), leaf=(one_leaf, .36), petal0=(petal(0), .36), petal1=(petal(1), .36), note=(note, .45), puff=(puff, .4), drop=(drop, .3), zed=(zed, .5))
HEARTS = dict(heart=heart, heart0=lambda s: heart(s, [ASH[2]] * 3))


def one(f, k=1.0):
    s = Sheet(44, 44, PEN, k); f(s)
    if s.cut(): s = Sheet(44, 44, PEN, k, int(4 * k + 3)); f(s); s.trim()  # it needs a little more room
    return s


JOBS = {"it_seal": lambda: one(seal, 1.35), **{f"ic_{n}{e}": (lambda f=f, k=k: one(f, k)) for n, f in SMALL.items() for e, k in (("", .5), ("_l", .68))}, "ic_bell_t": lambda: one(bell, .4), **{f"ic_{n}_{e}": (lambda f=f, k=k: one(f, k)) for n, f in HEARTS.items() for e, k in (("b", .8), ("c", 1))}, **{f"st_{n}{e}": (lambda f=f, k=k: one(f, k)) for n, f in dict(bull=can_drink, eday=shop_bag, fox=fox, dream=dream, spring=spring, ramen=ramen).items() for e, k in (("", .9), ("_b", 1.1))}, **{"mo_" + n: (lambda f=f, k=k: one(f, k)) for n, (f, k) in APPS.items()}, "ic_star_x": lambda: one(star, 1.3), "ic_star0_x": lambda: one(lambda s: star(s, ASH), 1.3), "ic_lock_x": lambda: one(lock, 1.27), **{"fx_" + n: (lambda f=f, k=k: one(f, k)) for n, (f, k) in FLYING.items()}, **{f"tr_{n}{e}": (lambda f=f, k=k: one(f, k)) for n, f in BADGES.items() for e, k in (("", 1), ("_b", 2.2))}, **{"it_" + n: (lambda f=f: one(f)) for n, f in THINGS.items()}, **{"crop_" + n: (lambda f=f: one(f)) for n, f in CROPS.items()}, **{"gear_" + n + e: (lambda f=f, k=k: one(f, k)) for n, f in GEAR.items() for e, k in (("", 1), ("_b", 2.2))},
        **{"lk_" + n + e: (lambda f=f, k=k: one(f, k)) for n, f in LUCK.items() for e, k in (("", 1.27), ("_s", .7))}, **{f"fig_{i:02d}{e}": (lambda f=f, k=k: one(f, k)) for i, f in enumerate(FIGURES) for e, k in (("", 1), ("_m", 1.6), ("_b", 3))},
        **{f"sky_{n}{'_n' if q else ''}{e}": (lambda n=n, q=q, k=k: one(weather(n, q), k)) for n in SKIES for q in ((False, True) if n in ("sun", "breeze") else (False,)) for e, k in (("", 1), ("_b", 2.6))}}
