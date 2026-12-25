P='/home/user/ntraholic-vita-port/port/art/goods.py'
s=open(P).read(); mark='CROPS = dict(radish=radish'; assert s.count(mark)==1
new='''# ---- pictures for goals and tasks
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
    m = s.oval(22, 22, 18, 18); t = np.radians(-14); up = m & ((s.X - 22) * np.sin(t) + (s.Y - 22) * np.cos(t) < 0); s.part(m, c[1], (s.lit(m, 5, 5), c[2])); s.fill(up, SKY[0]); s.fill(s.lit(m, 5, 5) & up, SKY[1]); s.fill(s.oval(14, 13, 2.500, 4, 40), WHITE[0]); s.ink([(4, 26.500), (40, 17.500)], inside=m, smooth=False)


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
THINGS = dict(lantern=lantern, dumbbell=dumbbell, ficus=ficus, ticket=ticket, record=record, note=note, disk=disk, clipboard=clipboard, cup=cup, bulb=bulb, tag=tag, pad=game_pad, sky=weather("breeze"))
'''
s=s.replace(mark,new+mark)
s=s.replace('''JOBS = {**{"crop_"''','''JOBS = {**{f"tr_{n}{e}": (lambda f=f, k=k: one(f, k)) for n, f in BADGES.items() for e, k in (("", 1), ("_b", 2.2))}, **{"it_" + n: (lambda f=f: one(f)) for n, f in THINGS.items()}, **{"crop_"''')
open(P,'w').write(s)
