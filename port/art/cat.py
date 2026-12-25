"""The cat on the railing: 45 cm high when it sits, on a rail 12 cm wide that goes down to the right. x = 0 is where its front paws stand, z = 0 the top of the rail."""
from sprite import *
from solid import *

FUR, SHADE, DEEP, DARKEST = HAIR; CREAM, GREY, DUSK = CLOTH; IRIS = rgb("7ebf53"); NOSE = rgb("aa5b52"); PINKISH = rgb("c4776a")
HEAD, HEAD_EATS, HEAD_SLEEPS = (2.6, 0, 37.5), (10.8, 0, 9.4), (14.5, -.8, 4.9)      # the middle of its head


def ear(side, back=0):
    a, b = np.array([-.4, side * 2.9, 3.2]), np.array([-.9 - back * 3, side * (4.3 + back * 2.6), 8.3 - back * 2.6]); axis = (b - a) / np.linalg.norm(b - a); across = np.cross(axis, [1, 0, 0]); across /= np.linalg.norm(across); front = np.cross(across, axis)
    def f(p):
        q = p - a; t = q @ axis; l = np.linalg.norm(b - a); w = 2.75 * np.clip(1 - t / (l + .35), .02, 1.2) ** .9; u, v = q @ across, q @ front; d = np.sqrt((u / w) ** 2 + (v / (w * .42)) ** 2) - 1; return np.maximum(np.maximum(d * w * .42, t - l), -t - .5) * .7
    return f


def skull():
    return joined(1.1, egg((0, 0, .5), (4.9, 5.0, 4.4)), egg((1.3, 2.5, -1.3), (3.3, 3.0, 2.8)), egg((1.3, -2.5, -1.3), (3.3, 3.0, 2.8)), egg((4.3, 0, -1.7), (2.2, 2.5, 1.8)), egg((3.7, 0, -2.9), (1.7, 1.7, 1.2)))


def paint(s, v, kinds, line=BLACK, jump=1.6, also=(), dark=.18):
    """Colours what a view shows. kinds: for each part a function (view, area) -> list of (area, light tone, dark tone)."""
    m = v.hit; s.fill(grown(m) & ~m, line); shade = calm((v.lit < dark) & m, m, 2)
    for i, kind in enumerate(kinds):
        k = m & (v.part == i)
        if not k.any(): continue
        for area, light, low in kind(v, k):
            a = area & k; s.fill(a & ~shade, light); s.fill(a & shade, low)
    s.fill(v.edges(jump, also) & m, line); return shade


def cut(s, at):
    """Only as large as what is on it; at: its pixel that lies on 0, 0, 0."""
    y, x = np.nonzero(s.px[..., 3]); a, b, c, d = x.min() - 1, y.min() - 1, x.max() + 2, y.max() + 2; a, b = max(0, a), max(0, b); o = Sheet(1, 1, s.pen); o.px = s.px[b:d, a:c].copy(); o.h, o.w = o.px.shape[:2]; o.at = (float(at[0] - a), float(at[1] - b)); return o


plain = lambda v, k: [(k, FUR, SHADE)]
sock = lambda v, k: [(k, CREAM, GREY)]


def stripes(v, k, along, wide=.95, every=6.2):
    back = v.n[..., 2] > .12; q = (along + 40 * every) % every - every / 2; return calm(k & back & (np.abs(q) < wide * np.clip((v.n[..., 2] - .1) * 2.2, 0, 1)), k, 1, 4)


# ---- sitting
def sitting(paw=0):
    w, h, at = 118, 150, (72, 116); s = Sheet(w, h, BLACK); body = joined(3.2, egg((-19, 0, 9.5), (8.5, 6.6, 9)), limb((-16, 0, 13, 7.6), (-5, 0, 23.5, 6.2)), egg((-2.2, 0, 22.5), (5.6, 5.4, 8)), limb((-3, 0, 28, 4.9), (0, 0, 35, 4.2)))
    far = joined(1.2, limb((-1.5, 3.2, 21, 3.1), (.6, 3, 10, 2.15), (1.2, 2.9, 2.2, 1.75)), egg((3, 2.9, 1.6), (2.8, 1.9, 1.6)))
    if paw == 0: near = joined(1.2, limb((-1.5, -3.4, 21, 3.1), (.2, -3.1, 10, 2.15), (.6, -3, 2.2, 1.75)), egg((2.4, -3, 1.6), (2.8, 1.9, 1.6)))
    elif paw == 1: near = joined(1.2, limb((-1.5, -3.6, 21, 3.1), (3.6, -5, 14, 2.2), (9.5, -5.4, 16, 1.8)), egg((11.4, -5.5, 16.8), (2.5, 2, 1.7)))
    else: near = joined(1.2, limb((-1.5, -3.6, 21, 3.1), (5, -5, 18, 2.2), (9, -5.4, 26, 1.8)), egg((9.8, -5.5, 28), (1.9, 2, 2.5)))
    haunch = joined(1.6, egg((-14.5, -4.6, 8.3), (8.2, 3.5, 7.8), turned(0, -14)), egg((-18, -3.5, 6), (6, 3.6, 5.6))); foot = joined(1, limb((-14, -6.2, 1.9, 1.9), (-6.5, -6.3, 1.8, 1.8)), egg((-5, -6.3, 1.6), (2.6, 1.9, 1.6)))
    v = View(w, h, at, [body, far, near, haunch, foot]); legs = lambda v, k: [(k, FUR, SHADE), (calm(k & (v.p[..., 2] - .5 * v.p[..., 0] < 11.5), k, 2), CREAM, GREY)]; lifted = lambda v, k: [(k, FUR, SHADE), (calm(k & (v.p[..., 0] > (4.2 if paw == 1 else 5.4)), k, 2), CREAM, GREY)]

    def coat(v, k):
        x, y, z = np.moveaxis(v.p, -1, 0); white = k & (x > np.where(z > 27, -.4 + .33 * (z - 27), -1.6 + .2 * (27 - z))); return [(k, FUR, SHADE), (stripes(v, k & (z > 12) & (z < 31), .7 * x + .72 * z + 1.2), SHADE, DEEP), (calm(white, k, 2), CREAM, GREY)]
    paint(s, v, [coat, legs, lifted if paw else legs, plain, sock], also=((3, 0, lambda p: p[..., 0] > -15.5), (4, 3, None))); return cut(s, at)


def tail(k, x=0):
    """Over the near edge of the rail and down; k: 0 to 4, from one side to the other."""
    d = (k - 2) * 2.2; w, h, at = 70, 96, (92, 38); s = Sheet(w, h, BLACK); way = [(-24, 0, 4.5, 2.2), (-26.5, -4, 4, 2.1), (-27, -7.6, 1.5, 2), (-26.5 + d * .1, -9, -5, 1.9), (-26 + d * .5, -9, -13, 1.8), (-24.5 + d, -9, -19, 1.7), (-21 + d * 1.2, -9, -21.5, 1.5)]
    v = View(w, h, at, [bent(way, 40)], behind=RAIL); z = v.p[..., 2]; paint(s, v, [lambda v, k: [(k, FUR, SHADE), (k & (np.abs((z + 3) % 6.5 - 1) < .55) & (z < 1) & (z > -17), SHADE, DEEP), (k & (z < -17.5), CREAM, GREY)]]); return cut(s, at)


# ---- the head by itself
def heads(yaw=0, pitch=12, eyes="open", place=HEAD, roll=0):
    """yaw: 0 looks at the viewer, to the right positive; eyes: open, shut, shy (wide, the ears laid back)."""
    w, h, c0 = 56, 60, np.array([28, 36]); s = Sheet(w, h, BLACK); t = turned(-45 + yaw, pitch, roll); at = (0, 0, 0); shy = eyes == "shy"; v = View(w, h, c0, [placed(skull(), at, t), placed(ear(1, shy), at, t), placed(ear(-1, shy), at, t)]); q = v.p @ t; x, y, z = np.moveaxis(q, -1, 0)

    def face(v, k):
        blaze = (np.abs(y) < .95 - .1 * (z - 1)) & (z < 4) & (x > 1); brow = k & (z > 2.1) & (z < 4.9) & (x > -1) & (np.abs(np.abs(y) - 2.3) < .33); return [(k, FUR, SHADE), (brow, SHADE, DEEP), (calm(k & ((np.hypot(y * .8, (z + 2.4)) < 3.1) & (x > 1.5) | (z < -2.6) | blaze), k, 1), CREAM, GREY)]
    ears = lambda v, k: [(k, FUR, SHADE), (calm(k & ((v.n @ t)[..., 0] > .45) & (z > 3.6) & (z < 7.2), k, 1), PINKISH, NOSE)]
    paint(s, v, [face, ears, ears], jump=1.4); see = lambda p: (flat(np.array(p) @ t.T) + c0, float((np.array([p[0], p[1] * 1.2, 0]) / np.hypot(p[0], p[1] * 1.2)) @ t.T @ EYE)); c = dict(k=BLACK, g=IRIS, w=WHITE[0], n=NOSE)
    for side in (1, -1):
        (u, r), f = see((4.3, side * 2.15, .5))
        if f < .3: continue
        wide = 5 if f > .72 else 4 if f > .5 else 3; pic = {"open": {5: ".kkk.\nkgkgk\nkgkgk\n.ggg.", 4: ".kk.\nkgkk\nkgkk\n.gg.", 3: ".k.\nkgk\nkgk\n.g."}, "shut": {5: "\nk...k\n.kkk.", 4: "\nk..k\n.kk.", 3: "\nk.k\n.k."}, "shy": {5: ".kkk.\nkgggk\nkgkgk\nkgggk\n.ggg.", 4: ".kk.\nkggk\nkgkk\n.gg.", 3: ".k.\nkgk\nkgk\n.g."}}[eyes][wide]
        s.rows(int(round(u - wide / 2)), int(round(r - 2)) + (1 if eyes == "shut" else 0), pic, c)
    (u, r), f = see((6.4, 0, -1.0))
    if f > .1 and pitch > -30: s.rows(int(round(u - 1.5)), int(round(r - 1)), "nnn\n.n.\n.k.\nk.k", c)
    return cut(s, c0 - flat(place))


# ---- eating and sleeping
def eating():
    w, h, at = 130, 120, (78, 74); s = Sheet(w, h, BLACK); body = joined(3, egg((-21, 0, 8.6), (8, 6.4, 8.4)), limb((-18, 0, 11.4, 7), (-8, 0, 14, 6.4), (-2, 0, 13.4, 5.6)), egg((-2.5, 0, 12.5), (5, 5.6, 6.5)), limb((1, 0, 13.4, 4.6), (7.5, 0, 10.4, 3.8)))
    leg = lambda y, x: joined(1.2, limb((-1.5 + x, y * 1.2, 11, 2.9), (-3 + x, y * 1.2, 5.4, 2.1), (0 + x, y, 1.9, 1.75)), egg((2 + x, y, 1.6), (2.7, 1.9, 1.6)))
    haunch = joined(1.6, egg((-17, -4.7, 7.6), (7.8, 3.4, 7.2), turned(0, -10)), egg((-20, -3.5, 5.6), (6, 3.6, 5.2))); foot = joined(1, limb((-15, -6.2, 1.9, 1.9), (-8, -6.3, 1.8, 1.8)), egg((-6.4, -6.3, 1.6), (2.6, 1.9, 1.6)))
    v = View(w, h, at, [body, leg(3.2, .8), leg(-3.4, 0), haunch, foot]); legs = lambda v, k: [(k, FUR, SHADE), (calm(k & (v.p[..., 2] < 6.5), k, 2), CREAM, GREY)]

    def coat(v, k):
        x, y, z = np.moveaxis(v.p, -1, 0); return [(k, FUR, SHADE), (stripes(v, k & (x < 1), x), SHADE, DEEP), (calm(k & (z < 9.6 - .3 * np.maximum(0, 2 - x)) & (x > -4), k, 2), CREAM, GREY)]
    paint(s, v, [coat, legs, legs, plain, sock], also=((3, 0, lambda p: p[..., 0] > -17), (4, 3, None))); return cut(s, at)


def sleeping():
    """Stretched out along the rail, its legs down on both sides."""
    w, h, at = 130, 130, (74, 62); s = Sheet(w, h, BLACK); t = turned(-14, -4, 0); body = joined(3, egg((-18, 0, 6.6), (7.4, 6.2, 6.6)), limb((-17, 0, 6.6, 6), (-8, 0, 7, 6.6), (3, 0, 6.6, 5.8)), egg((4, 0, 6.2), (5.4, 5.6, 5.6)), limb((6, 0, 6.6, 4.6), (12, -.4, 5.4, 3.8)))
    haunch = joined(1.8, egg((-16.5, -4.5, 5.4), (6.8, 3.2, 5.4), turned(0, -16)), limb((-13, -6.8, 3, 2.5), (-12, -8.4, -3, 2), (-11.4, -8.5, -8.6, 1.7))); hind = egg((-10.8, -8.6, -10.8), (1.7, 1.8, 2.4)); arm = joined(1.6, limb((3.5, -4.8, 6, 3.2), (5.4, -8, .4, 2.2), (6.2, -8.5, -7, 1.7)), egg((6.7, -8.6, -9.4), (1.7, 1.8, 2.5)))
    v = View(w, h, at, [body, haunch, hind, arm], behind=RAIL)

    def coat(v, k):
        x, y, z = np.moveaxis(v.p, -1, 0); return [(k, FUR, SHADE), (stripes(v, k & (x < 6), x + .8), SHADE, DEEP), (calm(k & (z < 4.2 + .2 * (x - 4)) & (x > 1), k, 2), CREAM, GREY)]
    paint(s, v, [coat, plain, sock, lambda v, k: [(k, FUR, SHADE), (calm(k & (v.p[..., 2] < -1.5), k, 2), CREAM, GREY)]], also=((1, 0, lambda p: p[..., 0] > -17), (2, 1, None), (3, 0, lambda p: p[..., 2] < 7))); return cut(s, at)


# ---- the dark place under it on the rail
def shade(parts, dx=1.6, dy=.9):
    """parts: what stands on the rail; where it is close above it the rail gets no light. Only on its top."""
    w, h, at = 150, 110, (84, 60); s = Sheet(w, h); Y, X = np.mgrid[0:h, 0:w] + .5; a, b = (X - at[0]) / 1.933, (Y - at[1]) / (.5 * 1.933); x, y = (a + b) / 2, (a - b) / 2; p = np.stack([x - dx, y + dy, np.full_like(x, .9)], -1).reshape(-1, 3); m = np.min([f(p) for f in parts], 0).reshape(h, w) < .9
    m = calm(m & (np.abs(y) < 5.7), np.abs(y) < 5.7, 2); s.fill(m, rgb("46464f")); return cut(s, at)


def shade_sit(): return shade([egg((-16, -.5, 4), (11, 7, 5)), egg((1.5, 0, 1.6), (4, 5, 2.4))])
def shade_eat(): return shade([egg((-17, -.5, 4), (11.5, 7, 5)), egg((1, 0, 1.6), (4.4, 5, 2.4)), drum((16.8, 0, 0), 4.6, 5.6, 4)])
def shade_sleep(): return shade([limb((-19, 0, 5.4, 5.8), (6, 0, 5, 5.2)), egg((14.5, -.6, 3.5), (5, 4.6, 4))])


# ---- its bowl, in front of its paws
def bowl(food, place=(16.8, 0, 0)):
    w, h, at = 60, 46, (30, 30); s = Sheet(w, h); parts = [without(drum((0, 0, 0), 4.4, 5.6, 4.2), egg((0, 0, 5.4), (4.9, 4.9, 3.4)))]; kinds = [lambda v, k: [(k, BLUE[1], BLUE[2]), (k & (v.p[..., 2] > 3.95) & (np.hypot(v.p[..., 0], v.p[..., 1]) > 4.3), BLUE[0], BLUE[0]), (k & (np.hypot(v.p[..., 0], v.p[..., 1]) < 4.85) & (v.n[..., 2] > .1) & (v.p[..., 2] < 3.95), BLUE[2], rgb("393b51"))]]
    if food == 1: parts += [egg((0, 0, 3.1), (4.2, 4.2, 1.9))]; kinds += [lambda v, k: [(k, WOOD[3], WOOD[4])]]
    if food == 2: parts += [joined(.5, egg((-.9, -.9, 4.2), (4.2, 1.6, 1.5), turned(45)), egg((3.1, 3.1, 4.9), (.7, 2, 1.1), turned(45)))]; kinds += [lambda v, k: [(k, STEEL[1], STEEL[2]), (k & (v.p[..., 2] < 4.1), WHITE[0], STEEL[1])]]
    v = View(w, h, at, parts); paint(s, v, kinds, PEN, jump=.9, also=((0, 1, None),) if food else (), dark=.05)
    if food == 1:
        for x, y in ((-2, -1), (0, -2), (1.6, .2), (-.4, 1), (2.2, -1.8), (-2.6, 1.6), (.8, 2.4)):
            u, r = flat((x, y, 4.6)) + at; s.fill(s.rect(int(u), int(r), 2, 1) & v.hit, WOOD[2])
    if food == 2:
        u, r = flat((-3.2, -3.4, 5)) + at; s.fill(s.rect(int(u), int(r), 1.5, 1.5), BLACK); a, b = flat((-1.9, -2.4, 5.2)) + at; s.ink([(a, b - 2), (a + 1, b), (a, b + 2)], STEEL[3], inside=v.hit, smooth=False)
    return cut(s, np.array(at) - flat(place))


# ---- what it brings: lies on the rail
def coins():
    w, h, at = 40, 30, (20, 18); s = Sheet(w, h); disc = lambda c, t=None: drum(c, 2.7, 2.7, .8, t); parts = [disc((-2.9, -.6, 0)), disc((3.1, .4, 0)), disc((-1.5, .6, .9), turned(20, 6))]; v = View(w, h, at, parts); top = lambda v, k: [(k, GOLD[2], GOLD[3]), (k & (v.n[..., 2] > .8), GOLD[1], GOLD[1])]; paint(s, v, [top] * 3, PEN, jump=.5, also=((0, 2, None), (1, 2, None), (0, 1, None)))
    for x, y, z in ((3.1, .4, .8), (-1.5, .6, 1.8)):
        u, r = flat((x, y, z)) + at; s.fill(s.rect(int(u) - 2, int(r), 4, 1), GOLD[2]); s.fill(s.rect(int(u) - 3, int(r) - 2, 3, 1), GOLD[0])
    return cut(s, at)


def ball():
    w, h, at = 30, 30, (15, 20); s = Sheet(w, h); t = turned(20, 24, 18); c = np.array([0, 0, 2.9]); v = View(w, h, at, [egg(c, (2.9, 2.9, 2.9))]); q = (v.p - c) @ t; paint(s, v, [lambda v, k: [(k, PINK[1], PINK[2]), (k & (q[..., 2] > 0), WHITE[1], WHITE[2])]], PEN); s.fill(v.hit & (np.abs(q[..., 2]) < .24), PEN); u, r = flat(c + (-.6, -1.2, 1.9)) + at; s.fill(s.rect(int(u) - 2, int(r), 3, 1) | s.rect(int(u) - 3, int(r) + 1, 1, 2), WHITE[0]); return cut(s, at)


LOOKS = {"ll": -52, "l": -26, "": 0, "r": 26, "rr": 52}
JOBS = {"cat_sit": sitting, "cat_paw1": lambda: sitting(1), "cat_paw2": lambda: sitting(2), "cat_eat": eating, "cat_sleep": sleeping, **{f"cat_tail{k}": (lambda k=k: tail(k)) for k in range(5)},
        **{f"cat_look{n}": (lambda y=y: heads(y)) for n, y in LOOKS.items()}, **{f"cat_up{n}": (lambda y=y: heads(y, 40)) for n, y in LOOKS.items()}, **{f"cat_shut{n}": (lambda y=LOOKS[n]: heads(y, 12, "shut")) for n in ("l", "", "r")}, "cat_shy": lambda: heads(8, 4, "shy"),
        "cat_eats": lambda: heads(50, -42, "shut", HEAD_EATS), "cat_sleeps": lambda: heads(10, -2, "shut", HEAD_SLEEPS, 8), "cat_shade": shade_sit, "cat_shade_eat": shade_eat, "cat_shade_sleep": shade_sleep, "cat_bowl0": lambda: bowl(0), "cat_bowl1": lambda: bowl(1), "cat_bowl2": lambda: bowl(2), "find_coins": coins, "find_ball": ball}
