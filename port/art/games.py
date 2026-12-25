"""What the three arcade games are made of. They are seen from the front (the tower) or straight from above (the meadow, the tray
with the coins); each has one view and one light, from the upper left."""
from props import *
from goods import ORANGE, berry, star, one

CARD = [rgb(c) for c in ("f7cf9a", "deb580", "be9064", "8a5f45")]


def box_(kind):
    """The front of a parcel, 212 x 34; the program cuts it to its width and draws the line around it."""
    s = Sheet(212, 34, None); base = ((CARD[1], CARD[0], CARD[2]), (CARD[2], CARD[1], CARD[3]), (CARD[0], WHITE[0], CARD[1]), (PINK[0], rgb("ecc6e4"), PINK[1]))[kind]; tape = ((CLOTH[1], CLOTH[2]), (RED[1], RED[2]), (BLUE[0], BLUE[1]), (GOLD[0], GOLD[1]))[kind]
    s.fill(s.rect(0, 0, 212, 34), base[0]); s.fill(s.rect(0, 0, 212, 3), base[1]); s.fill(s.rect(0, 28, 212, 6), base[2]); s.fill(s.rect(98, 0, 16, 34), tape[0]); s.fill(s.rect(98, 28, 16, 6), tape[1]); s.fill(s.rect(98, 0, 1, 34) | s.rect(113, 0, 1, 34), tape[1])
    s.fill(s.rect(140, 9, 30, 15), WHITE[1]); s.fill(s.rect(144, 13, 20, 2) | s.rect(144, 18, 13, 2), WHITE[3]); [s.fill(s.poly([(x, 20), (x + 5, 11), (x + 10, 20)]) | s.rect(x + 3, 20, 4, 4), base[2]) for x in (46, 62)]
    for x in (4, 200): s.fill(s.rect(x, 7, 6, 2) | s.rect(x, 24, 6, 2), base[2])
    return s


def moon_():
    s = Sheet(64, 64, None); m = s.oval(32, 32, 30, 30); s.fill(m, rgb("f7e8b8")); s.fill(s.lit(m, 7, 7), rgb("e3cf97")); [s.fill(s.oval(x, y, r, r) & m, rgb("e3cf97")) for x, y, r in ((22, 20, 6), (40, 28, 4), (27, 41, 7), (14, 33, 3))]; return s


def cloud_():
    """White, the program colours it."""
    s = Sheet(112, 44, None); m = s.oval(56, 22, 25, 20) | s.oval(30, 28, 20, 14) | s.oval(83, 28, 22, 14) | s.rect(12, 28, 90, 14) | s.oval(12, 34, 10, 8) | s.oval(100, 34, 10, 8); s.fill(m, WHITE[0]); s.fill(m & (s.Y > 30) & ~s.oval(24, 28, 11, 7) & ~s.oval(48, 29, 15, 7) & ~s.oval(80, 28, 16, 7), WHITE[2]); return s


def beam():
    """A piece of the crane's rail, 36 x 16; it goes on at both sides."""
    s = Sheet(36, 16, None); s.fill(s.rect(0, 0, 36, 16), GOLD[1]); s.fill(s.rect(0, 1, 36, 2), GOLD[0]); s.fill(s.rect(0, 12, 36, 3), GOLD[2])
    for x in (0, 18, 36): s.fill(s.poly([(x - 6, 12), (x, 4), (x + 6, 12)]), PEN)
    s.fill(s.rect(0, 0, 36, 1) | s.rect(0, 15, 36, 1), PEN); return s


def trolley():
    s = Sheet(52, 30); s.part(s.rect(6, 2, 40, 18), RED[1], (s.rect(6, 14, 40, 6), RED[2]), (s.rect(8, 4, 36, 2), RED[0])); [s.part(s.oval(x, 5, 4.5, 4.5), DARK[2], (s.oval(x - 1, 4, 1.6, 1.6), DARK[0])) for x in (13, 39)]; s.part(s.rect(20, 20, 12, 6), DARK[1]); return s


def street():
    """The pavement and the edge of the road, 540 x 40."""
    s = Sheet(540, 40, None); s.fill(s.rect(0, 0, 540, 40), DARK[2]); s.fill(s.rect(0, 0, 540, 14), rgb("8e8ea0")); s.fill(s.rect(0, 0, 540, 3), rgb("b4b4c4")); s.fill(s.rect(0, 14, 540, 6), DARK[0]); s.fill(s.rect(0, 20, 540, 1) | s.rect(0, 0, 540, 1), PEN); [s.fill(s.rect(x, 3, 1, 11), DARK[0]) for x in range(17, 540, 34)]; [s.fill(s.rect(x, 29, 44, 5), WHITE[2]) for x in range(20, 540, 92)]; return s


def turned_(k):
    """A place in a picture of 48 x 48 after k quarter turns to the right."""
    def f(x, y, *hard):
        x, y = x - 24, y - 24
        for _ in range(k): x, y = -y, x
        return (x + 24, y + 24, *hard)
    return f


def fox_head(k, out=False):
    """From above, 48 x 48; its body goes on at the left of it. k: quarter turns to the right. out: it has run into itself."""
    s = Sheet(48, 48); T = turned_(k); P = lambda *q: [T(*p) for p in q]; O = lambda x, y, rx, ry: s.oval(*T(x, y)[:2], *((rx, ry) if k % 2 == 0 else (ry, rx)))
    for d in (1, -1):                                                                  # ears
        Y = lambda y: 24 + d * y; e = s.poly(P((9, Y(19)), (8, Y(6)), (24, Y(8)), (20, Y(15)))); s.part(e, ORANGE[1]); s.fill(s.poly(P((11, Y(15.5)), (11, Y(8)), (19, Y(9)))), PEN)
    m = s.blob(P((6, 14), (18, 11), (31, 17), (43, 21), (46, 24), (43, 27), (31, 31), (18, 37), (6, 34), (3, 24))); s.part(m, ORANGE[0], (s.lit(m, 3, 3), ORANGE[1]))
    for d in (1, -1): Y = lambda y: 24 + d * y; s.fill(s.blob(P((20, Y(12)), (30, Y(4.5)), (44, Y(1.5)), (43, Y(4)), (30, Y(8)))) & m, WHITE[1])   # white cheeks
    s.fill(O(44.5, 24, 2.4, 2.6) & m, PEN); s.fill(s.poly(P((4, 21), (22, 22.5), (22, 25.5), (4, 27))) & m, ORANGE[1])
    for d in (1, -1):
        x, y = T(26, 24 + d * 6)[:2]
        if out: [s.ink([(x - 2.5, y - q * 2.5), (x + 2.5, y + q * 2.5)], EYES_) for q in (1, -1)]
        else: s.fill(s.oval(x, y, 2, 2), EYES_); s.fill(s.oval(x - .7, y - .7, .8, .8), WHITE[0])
    return s


EYES_ = BLACK


def meadow():
    """540 x 468: fifteen by thirteen fields of 36, grass and flowers from above."""
    w, h = 540, 468; s = Sheet(w, h, None); z = random.Random(5); a, b, c, d = rgb("5fa84e"), rgb("569c48"), rgb("7ebf53"), rgb("3f8441"); s.fill(s.rect(0, 0, w, h), a); s.fill(((s.X // 36 + s.Y // 36) % 2) < 1, b)
    for _ in range(70):
        x, y = z.randrange(8, w - 12), z.randrange(8, h - 10); t = c if z.random() < .55 else d
        for q, l in ((0, 5), (3, 8), (6, 4)): s.fill(s.rect(x + q, y + 8 - l, 2, l), t)
    for i in range(22):
        x, y = z.randrange(12, w - 12), z.randrange(12, h - 12); t = (WHITE[0], PINK[0], GOLD[0])[i % 3]; [s.fill(s.rect(x + u, y + v, 3, 3), t) for u, v in ((-3, 0), (3, 0), (0, -3), (0, 3))]; s.fill(s.rect(x, y, 3, 3), GOLD[1] if t != GOLD[0] else GOLD[3])
    return s


def berry_(): return one(berry, .84)
def star_(): return one(star, .84)


def tray():
    """540 x 468: a wooden tray with sixteen hollows on a dark cloth, from above. The hollows lie 110 apart, the first one at (105, 69)."""
    w, h = 540, 468; s = Sheet(w, h); s.fill(s.rect(0, 0, w, h), NAVY[1]); s.fill((((s.X + s.Y) // 18) % 2 < 1), rgb("34364a")); X, Y, L = 105 - 61, 69 - 61, 3 * 110 + 122
    def frame(x, y, l, n):
        m = s.rect(x, y, l, l)
        for i in range(n): m &= ~(s.rect(x, y + i * 3, (n - i) * 3, 3) | s.rect(x + l - (n - i) * 3, y + i * 3, (n - i) * 3, 3) | s.rect(x, y + l - 3 - i * 3, (n - i) * 3, 3) | s.rect(x + l - (n - i) * 3, y + l - 3 - i * 3, (n - i) * 3, 3))
        return m
    m = frame(X, Y, L, 3); s.fill(s.moved(m, 5, 6), NAVY[2]); s.part(m, WOOD[1], (s.lit(m, 6, 7), WOOD[2])); s.fill(m & ~s.moved(m, 3, 3), WOOD[0]); q = frame(X + 9, Y + 9, L - 18, 2); s.part(q, WOOD[2])
    for a, b, y in ((60, 190, 26), (260, 420, 31), (90, 300, 456 - 18), (330, 470, 444 - 10)): s.ink([(a, y), (b, y)], WOOD[2], smooth=False)
    for i in range(16):
        x, y = 105 + (i % 4) * 110, 69 + (i // 4) * 110; o = s.oval(x, y, 48, 48); s.part(o, WOOD[3]); s.fill(o & ~s.moved(o, 4, 5), WOOD[4]); s.fill(o & ~s.moved(o, -3, -3), rgb("a87552"))
    return s


def coin_():
    """96 x 100, in white tones: the program gives it its metal and its number."""
    s = Sheet(96, 100); m = s.oval(48, 46, 44, 44); low = s.moved(m, 0, 5); s.part(m | low, WHITE[4]); s.part(m, WHITE[2], (s.lit(m, 6, 7), WHITE[3])); s.fill(m & ~s.moved(m, 5, 5), WHITE[0]); i = s.oval(48, 46, 35, 35); s.fill(i, WHITE[1]); s.fill(i & ~s.moved(i, 4, 4), WHITE[3]); s.fill(i & ~s.moved(i, -3, -3), WHITE[0]); return s


JOBS = {**{f"ar_box{i}": (lambda i=i: box_(i)) for i in range(4)}, "ar_moon": moon_, "ar_cloud": cloud_, "ar_beam": beam, "ar_trolley": trolley, "ar_street": street, "ar_meadow": meadow, "ar_berry": berry_, "ar_star": star_, "ar_tray": tray, "ar_coin": coin_,
        **{f"ar_fox{k}{'x' if o else ''}": (lambda k=k, o=o: fox_head(k, o)) for k in range(4) for o in (False, True)}}
