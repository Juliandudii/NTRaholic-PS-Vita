"""What hangs on the balcony's railing: the flower boxes and what grows in them, and what one needs for them. On the grid of the game's own sprites.

Measured there: the rail is 12 cm wide and 5 cm high, one centimetre along it is 1.93 pixels to the side, one upwards 2.36 pixels."""
from sprite import *
from solid import *
import cat

CREAM = CLOTH[0]


# ---- the flower boxes: 54 cm long, 17 deep and 15 high, on two hooks at the outside of the rail, which goes down to the right
LONG, DEEP_, HIGH, BASE, BELOW, WIDE = 104, 32, 34, 84, 4, 23     # in pixels; BASE: rows above the rail, for what grows; BELOW: how much lower than the rail's top their rim is; WIDE: the rail's top
OX, OY = DEEP_ + 3, 20                                            # the pixel of a box's sheet that lies on the rail's front edge at its left end


def crate():
    s = Sheet(OX + LONG + WIDE, OY + BELOW + (LONG + DEEP_) // 2 + HIGH + 4); at = s.iso(OX, OY + BELOW + HIGH)
    for x in (17, LONG - 23):                                    # the hooks: flat iron over the rail, down at its front to the box
        m = s.poly([at(x, 0, HIGH + BELOW + 1), at(x + 6, 0, HIGH + BELOW + 1), at(x + 6, -WIDE, HIGH + BELOW + 1), at(x, -WIDE, HIGH + BELOW + 1)]); s.part(m, STEEL[1]); d = s.poly([at(x, 0, HIGH + BELOW + 1), at(x + 6, 0, HIGH + BELOW + 1), at(x + 6, 0, HIGH - 6), at(x, 0, HIGH - 6)]); s.part(d, STEEL[2]); s.ink([at(x + 1, -1, HIGH + BELOW + 1), at(x + 1, -WIDE + 1, HIGH + BELOW + 1)], STEEL[0], inside=m, smooth=False)
    s.box(at, 3, 3, 0, LONG - 6, DEEP_ - 6, HIGH - 8, CLAY[0], CLAY[1], CLAY[2])
    low = s.poly([at(3, DEEP_ - 3, HIGH - 10), at(LONG - 3, DEEP_ - 3, HIGH - 10), at(LONG - 3, DEEP_ - 3, HIGH - 14), at(3, DEEP_ - 3, HIGH - 14)]); s.fill(low & (s.px[..., :3] == CLAY[1]).all(2), CLAY[2])   # under the rim it is darker
    m, l, r = s.box(at, 0, 0, HIGH - 10, LONG, DEEP_, 10, CLAY[0], CLAY[1], CLAY[2]); hole = s.poly([at(4, 4, HIGH), at(LONG - 4, 4, HIGH), at(LONG - 4, DEEP_ - 4, HIGH), at(4, DEEP_ - 4, HIGH)]); s.part(hole, EARTH[2]); lower = s.poly([at(4, 4, HIGH - 5), at(LONG - 4, 4, HIGH - 5), at(LONG - 4, DEEP_ - 4, HIGH - 5), at(4, DEEP_ - 4, HIGH - 5)]) & hole; s.fill(lower, EARTH[1])
    rnd = np.random.RandomState(4)
    for _ in range(34):
        x, y = at(rnd.uniform(7, LONG - 9), rnd.uniform(7, DEEP_ - 7), HIGH - 5); s.fill(s.rect(int(x), int(y), 2 + rnd.randint(2), 1) & lower, EARTH[0])
    shine = s.poly([at(7, DEEP_ - 3, HIGH - 14), at(14, DEEP_ - 3, HIGH - 14), at(14, DEEP_ - 3, 3), at(7, DEEP_ - 3, 3)]); s.fill(shine & (s.px[..., :3] == CLAY[1]).all(2), CLAY[0]); s.ink([at(1, DEEP_, HIGH - 1), at(LONG - 1, DEEP_, HIGH - 1)], rgb("d58f80"), inside=l, smooth=False); s.at = (OX, OY); return s


def spots(n, a=12, b=LONG - 12, deep=.5):
    """Where the stems stand, on a sheet with BASE rows above the rail."""
    return [(OX + x - DEEP_ * deep, BASE + BELOW + (x + DEEP_ * deep) / 2 + 5) for x in np.linspace(a, b, n)]


def leaf(s, x, y, turn, long, wide, tone, rib=None):
    a = np.radians(turn); u, v = np.array([np.cos(a), -np.sin(a)]), np.array([np.sin(a), np.cos(a)]); p = lambda t, q: tuple(np.array([x, y]) + u * t * long + v * q * wide)
    m = s.fill(s.blob([(*p(0, 0), 1), p(.35, .5), p(.75, .34), (*p(1, 0), 1), p(.75, -.34), p(.35, -.5)]), tone)
    if rib: s.ink([p(.1, 0), p(.85, 0)], rib, inside=m, smooth=False)


def bed(draw, tall=BASE):
    """Plants of one box: drawn without lines, then one line around all of them."""
    s = Sheet(OX + LONG + 6, BASE + BELOW + (LONG + DEEP_) // 2 + 18); g = Sheet(s.w, s.h); draw(g, np.random.RandomState(7)); s.paste(g, pen=PEN); s.at = (OX, BASE); return cat.cut(s, s.at)


def fruit(g, x, y, r, tones, star=True):
    m = g.oval(x, y, r, r); ring = grown(m) & ~m & (g.px[..., 3] > 0); g.fill(ring, PEN); g.fill(m, tones[0]); g.fill(m & ~shifted(g.oval(x, y, r, r), -2, -1), tones[1]); g.fill(g.rect(int(x - r * .5), int(y - r * .5), 2, 1) & m, WHITE[0])
    if star:
        g.rows(int(x) - 2, int(y - r) - 1, "g.g.g\n.ggg.", dict(g=LEAF[2]))


def sprout(g, rnd):
    for x, y in spots(6):
        g.ink([(x, y), (x, y - 6)], LEAF[1], smooth=False)
        leaf(g, x, y - 5, 150 + rnd.randint(-12, 12), 7, 5, LEAF[1]); leaf(g, x, y - 5, 35 + rnd.randint(-12, 12), 8, 5, LEAF[0])


def radish(ripe):
    def f(g, rnd):
        for x, y in spots(4, 14, LONG - 14):
            for k, a in enumerate((165, 20, 130, 55, 95)):
                l = (17 if ripe else 11) + rnd.randint(0, 5); leaf(g, x, y - 3, a + rnd.randint(-8, 8), l, l * .42, LEAF[(2, 2, 1, 1, 0)[k]], LEAF[(3, 3, 2, 2, 1)[k]])
            if ripe:
                fruit(g, x + .5, y + 1, 5, [rgb("d9486e"), rgb("9c2f55")], False); g.fill(g.rect(int(x) - 1, int(y) + 5, 3, 2), CREAM)
    return f


def basil(ripe):
    def f(g, rnd):
        for x, y in spots(5 if ripe else 4, 10, LONG - 10):
            t = (30 if ripe else 17) + rnd.randint(-3, 4); g.ink([(x, y), (x, y - t)], LEAF[3], smooth=False)
            for h in np.arange(5, t + 1, 5.5):
                for a in ((165, 15) if int(h) % 2 else (140, 40)):
                    w = 11 - 4 * h / t; leaf(g, x, y - h, a + rnd.randint(-10, 10), w + 2, w * .7, LEAF[2 if h < t * .4 else 1], LEAF[3 if h < t * .4 else 2])
            for a in (125, 90, 55): leaf(g, x, y - t + 2, a, 9, 6, LEAF[0], LEAF[1])
    return f


def tomato(ripe):
    def f(g, rnd):
        for x, y in spots(3, 16, LONG - 16):
            t = 62 if ripe else 36; g.fill(g.rect(int(x) + 2, int(y) - (t + 9 if ripe else 50), 2, t + 9 if ripe else 50), WOOD[2]); g.fill(g.rect(int(x) + 3, int(y) - (t + 9 if ripe else 50), 1, t + 9 if ripe else 50), WOOD[3])
            g.ink([(x, y), (x + 1, y - t * .5), (x - 1, y - t)], LEAF[2]); g.ink([(x + 1, y), (x + 2, y - t * .5), (x, y - t)], LEAF[2])
            for i, h in enumerate(np.arange(7, t - 3, 7.5)):         # every leaf is a small twig with five blades, hanging a little
                side = 1 if (i + int(x) // 9) % 2 else -1; l = 13 - 5 * h / t + rnd.randint(-1, 2)
                for back in (1, 0):
                    q = side * (-.62 if back else 1)
                    for u, a, k in ((.5, 60, 0), (.55, -48, 1), (.95, 34, 1), (1., -30, 2), (1.05, 4, 0)):
                        px, py = x + q * l * u, y - h - 3 * u + 4 * u * u; w = (8 - 2 * h / t) * (.8 if back else 1); leaf(g, px, py, (a if q > 0 else 180 - a) + rnd.randint(-8, 8), w, w * .62, LEAF[2 if back else (0, 1, 1)[k]], LEAF[3 if back else (1, 2, 2)[k]])
            for a in (150, 120, 90, 60, 30): leaf(g, x, y - t + 3, a, 9, 4.6, LEAF[0 if a in (90, 60) else 1], LEAF[1 if a in (90, 60) else 2])
            if ripe:
                for q, (dx, h) in enumerate(((-8, 12), (9, 17), (1, 25), (-9, 32), (8, 38), (-3, 47))): fruit(g, x + dx, y - h, 4.6, RED[1:] if (q + int(x)) % 4 else [GOLD[1], GOLD[2]])
    return f


def chili(ripe):
    def f(g, rnd):
        for x, y in spots(4, 13, LONG - 13):
            t = 40 if ripe else 24; g.ink([(x, y), (x, y - t * .6)], LEAF[3], smooth=False); g.ink([(x + 1, y), (x + 1, y - t * .6)], LEAF[3], smooth=False)
            for i, (dx, dh) in enumerate(((-5, .42), (5, .46), (-2, .58), (3, .66), (0, .78))):
                leaf(g, x + dx * .4, y - t * dh, (150, 30, 120, 60, 90)[i], 10, 5.5, LEAF[(2, 2, 1, 1, 1)[i]], LEAF[(3, 3, 2, 2, 2)[i]])
            for i in range(13 if ripe else 9):
                a = 20 + 140 * i / (12 if ripe else 8) + rnd.randint(-8, 8); h = t * (.35 + .5 * np.sin(np.radians(a))); leaf(g, x + np.cos(np.radians(a)) * 4, y - h, a, 13, 5.5, LEAF[(2, 1, 0)[i % 3]], LEAF[(3, 2, 1)[i % 3]])
            if ripe:
                for q, (dx, h) in enumerate(((-9, 26), (9, 24), (-3, 17), (4, 33), (12, 14))):
                    c = RED if (q + int(x)) % 5 else [None, LEAF[0], LEAF[1]]; px, py = int(x + dx), int(y - h); m = g.poly([(px - 1.6, py), (px + 2.2, py), (px + 2.4, py + 4), (px + 1.2, py + 8), (px - 1.4 + 1.6 * (dx > 0), py + 12), (px - .8, py + 7), (px - 1.8, py + 4)]); g.fill(grown(m) & ~m & (g.px[..., 3] > 0), PEN); g.fill(m, c[1]); g.fill(m & g.rect(px + 1, py, 3, 12), c[2]); g.fill(g.rect(px - 1, py - 2, 3, 2), LEAF[2])
    return f


def berry(ripe):
    def f(g, rnd):
        for x, y in spots(5 if ripe else 4, 9, LONG - 9):
            for k, a in enumerate((172, 8, 140, 40, 105, 75)):
                l = (15 if ripe else 10) + rnd.randint(0, 3); leaf(g, x, y - 1, a + rnd.randint(-6, 6), l, l * .62, LEAF[(2, 2, 1, 1, 0, 0)[k]], LEAF[(3, 3, 2, 2, 1, 1)[k]])
            if ripe:
                px, py = int(x) - 5, int(y) + 7; m = g.blob([(px, py), (px + 4, py - 1), (px + 8, py), (px + 7, py + 5), (px + 4, py + 9), (px + 1, py + 5)]); g.fill(grown(m) & ~m & (g.px[..., 3] > 0), PEN); g.fill(m, RED[1]); g.fill(m & g.rect(px + 5, py - 2, 5, 14), RED[2])
                for u, v in ((2, 2), (5, 3), (3, 5)): g.fill(g.rect(px + u, py + v, 1, 1), GOLD[0])
                g.rows(px + 1, py - 2, "g.g.g.g\n.ggggg.", dict(g=LEAF[1]))
            if rnd.rand() < .6 or not ripe: g.rows(int(x) + 3, int(y) - 12, ".w.\nwyw\n.w.", dict(w=WHITE[0], y=GOLD[1]))
    return f


def rose(ripe):
    P1, P2, P3 = rgb("e08aa0"), rgb("c45a78"), rgb("8d3452")

    OPEN = "....kkkkk....\n..kkLLlllkk..\n.kLlllmmmllk.\nkLlmmdddmmllk\nkllmdLlmddmlk\nklmddlmmdmmlk\nkllmmdddmmllk\nkmllmmmmmllmk\n.kmmllllllmk.\n..kkmmmmmkk..\n....kkkkk...."; SMALL = "..kkkkk..\n.kLllmmk.\nkLlmddmlk\nklmdLmdlk\nkllmddmlk\n.kmllmmk.\n..kkkkk.."

    def bloom(g, cx, cy, small):
        g.rows(cx - 3, cy + (1 if small else 3), "g.g.g.g\n.ggggg.\n..ggg..", dict(g=LEAF[2])); g.rows(cx - (4 if small else 6), cy - (5 if small else 7), SMALL if small else OPEN, dict(k=PEN, l=P1, L=rgb("f2c0cc"), m=P2, d=P3))

    def f(g, rnd):
        heads = []
        for i, (x, y) in enumerate(spots(4, 13, LONG - 13)):
            t = (52 if ripe else 30) + (4, -7, 7, -3)[i]; bow = (-3, 2, -1, 4)[i]; top = (x + bow, y - t); g.ink([(x, y), (x + bow * .1, y - t * .5), top], LEAF[3]); g.ink([(x + 1, y), (x + 1 + bow * .1, y - t * .5), (top[0] + 1, top[1])], LEAF[2])
            for j, h in enumerate(np.arange(5, t - 5, 5.6)):
                side = 1 if j % 2 else -1; bx = x + bow * (h / t) ** 2
                for k in range(3 if h < t * .55 else 2): leaf(g, bx, y - h, 90 - side * (78 - 30 * k) + rnd.randint(-10, 10), 12 - 3 * h / t, 7, LEAF[(2, 1, 1)[k] if h < t * .5 else (1, 0)[k]], LEAF[3 if h < t * .5 else 2])
            heads.append((int(top[0]), int(top[1]) - 3, i)); side = (1, -1, 1, -1)[i]
            if ripe:
                bx, by = int(x + side * 9), int(y - t * .55); g.ink([(x, y - t * .3), (bx, by)], LEAF[3], smooth=False); g.fill(g.oval(bx, by - 2, 3, 4), LEAF[1]); g.fill(g.oval(bx, by - 4, 2, 3), P2); g.fill(g.rect(bx - 1, by - 7, 1, 2), P1)
        for x, y, i in heads:
            if ripe: bloom(g, x, y, i == 3)
            else: g.fill(g.oval(x + .5, y + 1, 2.8, 4), LEAF[1]); g.fill(g.oval(x + .5, y - 1, 1.6, 2.6), P1)
    return f


def weeds(g, rnd):
    for x, y in spots(3, 10, 40, .8):
        for a in (160, 130, 100, 70, 40, 20): leaf(g, x + rnd.randint(-2, 3), y, a + rnd.randint(-8, 8), 15 + rnd.randint(0, 9), 3.6, [rgb("8f974a"), rgb("6d7a3a"), rgb("4f5a30")][rnd.randint(3)])


def can(turn=0):
    """The watering can, held over a box from the rail: its spout comes towards the viewer. turn: how far it is tipped."""
    w, h, at = 110, 120, (62, 74); s = Sheet(w, h); t = turned(-90, -turn); o = np.array([0, 0, 6.5]); P = lambda f: placed(f, (0, 0, 0), t); L = lambda *way: limb(*[(x, y, z - 6.5, r) for x, y, z, r in way])
    body = P(joined(.5, drum((0, 0, -6.5), 6.4, 6.0, 11.6), drum((0, 0, 4.9), 6.0, 4.6, 1.6))); mouth = P(without(drum((-1.2, 0, 6.2), 3.4, 3.6, 1.2), drum((-1.2, 0, 6.6), 2.9, 3, 2))); spout = P(L((5, 0, 3, 1.7), (10, 0, 8.4, 1.25), (14.4, 0, 13.6, 1.0))); rose_ = P(placed(drum((0, 0, 0), 1.1, 3.1, 2.2), (14.2, 0, 13.4 - 6.5), turned(0, 0) @ turned(0, -52)))
    grip = P(bent([(x, y, z - 6.5, r) for x, y, z, r in ((3.6, 0, 11.6, .8), (2.4, 0, 17, .8), (-3, 0, 19.4, .8), (-8.4, 0, 16.4, .8), (-9.6, 0, 9.4, .8), (-6, 0, 4, .8))], 30)); v = View(w, h, at, [body, mouth, spout, rose_, grip]); q = v.p @ t
    hoop = lambda v, k: [(k, STEEL[1], STEEL[2]), (k & (v.lit > .8), STEEL[0], STEEL[0]), (k & (np.abs(q[..., 2] + 4.4) < .5), STEEL[2], STEEL[3])]
    cat.paint(s, v, [hoop, lambda v, k: [(k, STEEL[0], STEEL[1]), (k & (np.hypot(q[..., 0] + 1.2, q[..., 1]) < 2.9), STEEL[3], STEEL[4])], lambda v, k: [(k, STEEL[1], STEEL[2])], lambda v, k: [(k, STEEL[0], STEEL[1])], lambda v, k: [(k, STEEL[2], STEEL[3])]], PEN, jump=1.1, also=((1, 0, None), (2, 0, None), (3, 2, None)), dark=.3)
    o = cat.cut(s, at); o.spout = flat(np.array([15.6, 0, 14.6 - 6.5]) @ t.T); return o


def zed():
    s = Sheet(10, 10); s.rows(1, 1, "kkkkkkkk\nkwwwwwwk\nkkkkwwwk\n..kwwwk.\n.kwwwk..\nkwwwkkkk\nkwwwwwwk\nkkkkkkkk", dict(k=PEN, w=WHITE[0])); s.at = (5, 5); return s


SIGNS = {  # what a box needs, in a white bubble
    "drop": (".....k.....\n....kdk....\n....kdk....\n...kdddk...\n...kdddk...\n..kdddddk..\n.kdwddddek.\n.kdwddddek.\n.kddddddek.\n..kddddek..\n...kkkkk...", dict(k=PEN, d=BLUE[0], e=BLUE[1], w=WHITE[0])),
    "ripe": (".....k.....\n....kgk....\n....kgk....\n.kkkgggkkk.\nkgggwwggggk\n.kggwwgggk.\n..kgggggk..\n..kgggook..\n.kggkkkook.\n.kgk...kok.\n.kk.....kk.", dict(k=PEN, g=GOLD[1], o=GOLD[2], w=GOLD[0])),
    "weed": ("k.........k\nlk..k.k..kl\nllk.lkl.kll\n.llklklkll.\n..llklkll..\nk..lllll..k\nllk.lml.kll\n.lllmmmlll.\n..kmmmmmk..\n...krrrk...\n....kkk....", dict(k=PEN, l=rgb("8f974a"), m=rgb("6d7a3a"), r=EARTH[0])),
    "plus": ("...kkkkk...\n...kgggk...\n...kgdek...\nkkkkgdekkkk\nkgggddggggk\nkgddddddddk\nkeeeddeeeek\nkkkkgdekkkk\n...kgdek...\n...keeek...\n...kkkkk...", dict(k=PEN, g=LEAF[0], d=LEAF[0], e=LEAF[1])),
}


def sign(name):
    s = Sheet(27, 30); m = s.blob([(3, 2, 1), (24, 2, 1), (25, 4), (25, 18), (24, 20, 1), (17.500, 20, 1), (13.500, 27, 1), (9.500, 20, 1), (3, 20, 1), (2, 18), (2, 4)], .3); s.part(m, WHITE[0], (s.rect(0, 18, 30, 12), WHITE[2])); s.fill(s.rect(11, 19, 5, 2), WHITE[2]); s.rows(8, 5, *SIGNS[name]); s.at = (13.5, 27); return s


def feather(k):
    """The toy at the end of its string; k: 0 to 2, how the air bends it."""
    s = Sheet(46, 48); d = (k - 1) * 7; P = [(PINK[0], PINK[1], PINK[2]), (BLUE[0], BLUE[1], BLUE[2]), (GOLD[0], GOLD[1], GOLD[2])]
    for i, (ex, ey) in enumerate(((9 + d, 36), (37 + d, 36), (23 + d, 43))):
        a = np.array([23, 9.]); b = np.array([min(43, max(3, ex)), ey], float); u = (b - a) / np.hypot(*(b - a)); v = np.array([-u[1], u[0]]); l = np.hypot(*(b - a)); q = lambda t, w: tuple(a + u * t * l + v * w); m = s.blob([(*q(0, 0), 1), q(.3, 3.6), q(.7, 5.2), (*q(1, 0), 1), q(.7, -5.2), q(.3, -3.6)]); c = P[i]
        s.part(m, c[0], (s.poly([q(-.1, 0), q(1.1, 0), q(1.1, 12), q(-.1, 12)]), c[1])); s.ink([q(.05, 0), q(.95, 0)], c[2], inside=m, smooth=False)
        for t in (.45, .7): s.ink([q(t, 0), q(t + .14, 5)], c[2], inside=m, smooth=False)
    knot = s.oval(23, 7, 3.4, 3.4); s.part(knot, WOOD[2], (s.oval(24.500, 8.500, 2.500, 2.500), WOOD[3])); s.at = (23, 4); return s


def petal(k):
    """A cherry petal in the air: 0 and 1 small, seen from the side and turned towards us; 2 and 3 the same closer to us."""
    s = Sheet(16, 11); c = dict(k=rgb("b8677d"), p=rgb("f2c4d4"), w=rgb("fbe3ea"), d=rgb("dca3b8")); s.rows(1, 1, ("..kkkkkkk.\n.kwwpppppk\nkpppppppdk\n.kkpddddk.\n...kkkkk..", "...kkkk...\n.kkwwppkk.\nkwwpppppdk\nkppppppdk.\nkpppppdddk\n.kkddddkk.\n...kkkk...",
      "....kkkkkkk..\n..kkwwwppppk.\n.kwwppppppddk\nkpppppppdddk.\n.kkppddddkk..\n...kkkkkk....", "....kkkkk....\n..kkwwwppkk..\n.kwwpppppppk.\nkwppppppppddk\nkpppppppppdk.\nkppppppppdddk\n.kpppppddddk.\n..kkddddkkk..\n....kkkk.....")[k], c); return s


PLANTS = {"radish": radish, "basil": basil, "tomato": tomato, "chili": chili, "berry": berry, "rose": rose}
JOBS = {**cat.JOBS, "cat_zed": zed, **{n: (lambda k=k: petal(k)) for k, n in enumerate(("petal0", "petal1", "petalb0", "petalb1"))}, "box": crate, "sprout": lambda: bed(sprout), "weed": lambda: bed(weeds), **{f"can{k}": (lambda k=k: can((0, 18, 36)[k])) for k in range(3)}, **{"sign_" + n: (lambda n=n: sign(n)) for n in SIGNS}, **{f"feather{k}": (lambda k=k: feather(k)) for k in range(3)}, **{f"{n}{k + 1}": (lambda f=f, k=k: bed(f(k == 1))) for n, f in PLANTS.items() for k in range(2)}}
