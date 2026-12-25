"""Things as large as furniture, for the pages that show one: a corner of the room and what stands in it. Drawn with sprite.py in
the view of the game's rooms; one pixel of a drawing is one pixel of the screen."""
import random
from goods import *

FLOOR, WALL, SKIRT, SEAM = [rgb(c) for c in ("f6e4b2", "e0ca9a", "ccbc8c")], [rgb(c) for c in ("ece9e2", "e2e0dc", "cdc9c4")], [rgb(c) for c in ("7d6054", "6a5048")], rgb("6e6460")
LACQUER = [rgb(c) for c in ("e0605c", "d25151", "a03a45", "7d2a38")]


def on(at, plane, c, x, z, r, n=48, q=1.0):
    """A circle on one side of a box: plane 0 looks to the left (y = c), 1 to the right (x = c), 2 upwards (z = c)."""
    t = np.linspace(0, 2 * np.pi, n, False); return [at(x + np.cos(a) * r, c, z + np.sin(a) * r * q) if plane == 0 else at(c, x + np.cos(a) * r, z + np.sin(a) * r * q) if plane == 1 else at(x + np.cos(a) * r, z + np.sin(a) * r, c) for a in t]


def corner():
    """A corner of the room, 452 x 300."""
    w, h, cx, cy = 452, 300, 236, 92; s = Sheet(w, h); L, R = s.X < cx, s.X >= cx; edge = np.where(L, cy + (cx - s.X) / 2, cy + (s.X - cx) / 2); wall = s.Y < edge; s.fill(wall & L, WALL[0]); s.fill(wall & R, WALL[1]); s.fill(~wall, FLOOR[1])
    k = ~wall; s.fill(k & (s.Y < edge + 16) & L, FLOOR[2]); lit = s.poly([(150, 330), (330, 240), (452, 301), (452, 330)]) | s.poly([(60, 300), (214, 223), (300, 266), (232, 300)]); s.fill(k & lit, FLOOR[0])
    for i in range(-14, 16):
        y = cy + 11 + i * 22 - cx / 2; s.ink([(0, y), (w, y + w / 2)], SEAM, inside=k, smooth=False)  # the planks run down to the right
    b = (s.Y >= edge - 11) & wall; s.fill(b & L, SKIRT[0]); s.fill(b & R, SKIRT[1])
    for d in (0, -11): s.ink([(0, cy + cx / 2 + d), (cx, cy + d), (w, cy + (w - cx) / 2 + d)], smooth=False)
    s.ink([(cx, 0), (cx, cy)], smooth=False); return s


def machine():
    """The capsule machine, 188 x 286. Its glass is empty; pile and glass come on top of it."""
    s = Sheet(188, 286); at = s.iso(94, 192); W, H = 84, 80
    for x, y in ((6, 72), (72, 72), (72, 6)): s.box(at, x, y, -8, 10, 10, 10, DARK[1], DARK[2], DARK[3])
    m, l, r = s.box(at, 0, 0, 0, W, W, H, LACQUER[0], LACQUER[1], LACQUER[2])
    s.fill(s.poly([at(1, W, 8), at(W, W, 8), at(W, W, 0), at(1, W, 0)]) & l, LACQUER[2]); s.fill(s.poly([at(W, 0, 8), at(W, W, 8), at(W, W, 0), at(W, 0, 0)]) & r, LACQUER[3])
    p = s.poly([at(6, W, 72), at(34, W, 72), at(34, W, 54), at(6, W, 54)]); s.part(p, WHITE[1])  # the price, written by the program
    c = s.poly(on(at, 0, W, 54, 36, 24)); s.part(c, GOLD[1], (s.lit(c, 3, 3), GOLD[2])); i = s.poly(on(at, 0, W, 54, 36, 19)); s.fill(grown(i) & ~i, GOLD[2])
    s.part(s.poly([at(12, W, 40), at(17, W, 40), at(17, W, 22), at(12, W, 22)]), DARK[4])  # for the coin
    for i, g in enumerate((".#. ### #.. ### ..# ### .#.", "### #.. ##. ..# ##.", "### #.# #.# #.# ###")):    # $50, printed on the side
        r = g.split(); n = len(r); [s.fill(s.poly([at(x, W, z), at(x + 1.9, W, z), at(x + 1.9, W, z - 1.9), at(x, W, z - 1.9)]), RED[2]) for j, q in enumerate(r) for k, c in enumerate(q) if c == "#" for x, z in [(10 + i * 7.4 + k * 1.9, 63 + n * .95 - j * 1.9)]]
    h = s.poly([at(W, 22, 50), at(W, 64, 50), at(W, 64, 10), at(W, 22, 10)]); s.part(h, DARK[4]); s.fill(s.poly([at(W, 22, 50), at(W, 27, 50), at(W, 27, 15), at(W, 22, 10)]) & h, DARK[2]); t = s.box(at, W - 8, 20, 6, 16, 46, 5, LACQUER[0], LACQUER[1], LACQUER[2])
    g = s.poly([at(4, 4, 172), at(80, 4, 172), at(80, 4, H), at(80, 80, H), at(4, 80, H), at(4, 80, 172)]); s.part(g, SKY[0], (s.poly([at(80, 4, 172), at(80, 80, 172), at(80, 80, H), at(80, 4, H)]), SKY[1])); s.box(at, 0, 0, 172, W, W, 12, LACQUER[0], LACQUER[1], LACQUER[2]); return s


DYES = [RED, GOLD, LEAF, BLUE, PINK, [rgb("f2a04a"), rgb("dd7a2c"), rgb("a4521f")]]


def ball(s, x, y, r, c, turn):
    m = s.oval(x, y, r, r); a = np.radians(turn); up = m & ((s.X - x) * np.sin(a) + (s.Y - y) * np.cos(a) < 0); s.part(m, c[1], (s.lit(m, 3, 3), c[2])); s.fill(up, WHITE[1]); s.fill(s.lit(m, 3, 3) & up, WHITE[2]); d = r + 1; s.ink([(x - d * np.cos(a), y + d * np.sin(a)), (x + d * np.cos(a), y - d * np.sin(a))], inside=m, smooth=False); s.fill(s.oval(x - r * .4, y - r * .5, 1.500, 1.500) & m, WHITE[0])


def pile(step):
    """What lies in the machine; three states, for shaking it. 188 x 286 like the machine."""
    s = Sheet(188, 286); at = s.iso(94, 192); z = random.Random(5); inside = s.poly([at(5, 5, 172), at(79, 5, 172), at(79, 5, 81), at(79, 79, 81), at(5, 79, 81), at(5, 79, 172)]); q = random.Random(20 + step)
    for row in range(10):
        for i in range(10):
            x, c, t = 6 + i * 20 + (10 if row % 2 else 0) + z.uniform(-3, 3), z.randrange(6), z.uniform(-70, 70); d = abs(x - 94); y = 76 + row * 13 + z.uniform(-3, 3)  # from the back to the front, on a level between the glass's four sides
            if y < 74 + d / 2 + z.uniform(-4, 4) or y > 192 - d / 2: continue
            if step: x += q.uniform(-3, 3); y -= q.uniform(0, 7); t += q.uniform(-40, 40)
            ball(s, x, y, 11, DYES[c], t)
    lid = s.poly([at(0, 0, 184), at(84, 0, 184), at(84, 0, 172), at(84, 84, 172), at(0, 84, 172), at(0, 84, 184)]); s.clear(~inside | grown(lid)); return s


def glass():
    """Its edges and what shines on it. 188 x 286."""
    s = Sheet(188, 286); at = s.iso(94, 192)
    for a in ([at(80, 80, 172), at(80, 80, 80)],): s.ink(a, smooth=False)
    for x, w in ((14, 5), (23, 2)): s.fill(s.poly([at(x, 80, 164), at(x + w, 80, 164), at(x + w, 80, 92), at(x, 80, 92)]), WHITE[0])
    s.fill(s.poly([at(80, 14, 164), at(80, 11, 164), at(80, 11, 108), at(80, 14, 108)]), WHITE[0]); return s


def crank(step):
    """The crank in eight positions of half a turn, 56 x 76, its middle at (28, 38): it lies on the side of the machine that looks to the left."""
    s = Sheet(56, 76); at = s.iso(28, 38); a = np.radians(step * 22.500); u, v = (np.cos(a), np.sin(a)), (-np.sin(a), np.cos(a)); q = lambda l, d: at(u[0] * l + v[0] * d, 0, u[1] * l + v[1] * d)
    b = s.poly([q(-17, -5), q(17, -5), q(17, 5), q(-17, 5)]); low = s.moved(b, 3, 2); s.part(b | low | s.moved(b, 1, 1) | s.moved(b, 2, 1), WHITE[3]); s.part(b, WHITE[1], (s.poly([q(-17, -5), q(17, -5), q(17, -1), q(-17, -1)]), WHITE[2])); m = s.poly(on(at, 0, 0, 0, 0, 5)); s.part(m, GOLD[1]); return s


def player():
    """The record player, 344 x 206: a chest of the wood of the television's stand."""
    s = Sheet(344, 206); at = s.iso(144, 32); W, D, H = 196, 140, 26
    for x, y in ((8, 118), (176, 118), (176, 8)): s.box(at, x, y, -5, 14, 14, 6, DARK[1], DARK[2], DARK[3])
    m, l, r = s.box(at, 0, 0, 0, W, D, H, WOOD[1], WOOD[2], WOOD[3]); i = s.poly([at(6, 6, H), at(W - 6, 6, H), at(W - 6, D - 6, H), at(6, D - 6, H)]); s.part(i, WHITE[2], (s.poly([at(6, 6, H), at(120, 6, H), at(60, D - 6, H), at(6, D - 6, H)]), WHITE[1]))
    for a, b in (((4, 20), (70, 19)), ((90, 9), (150, 10)), ((30, 8), (60, 9)), ((110, 20), (180, 19))): s.ink([at(a[0], D, a[1]), at(b[0], D, b[1])], WOOD[3], inside=l, smooth=False)
    d = s.poly(on(at, 2, H, 74, 70, 62)); s.part(d, STEEL[2], (s.moved(d, 0, -2), STEEL[1])); b = s.poly(on(at, 2, H, 166, 30, 17)); s.part(b, STEEL[1], (s.lit(b, 3, 2), STEEL[2]))
    for x, y, q in ((166, 112, 11), (140, 120, 7)): e = s.poly(on(at, 2, H, x, y, q)); s.part(e | s.moved(e, 0, -3) | s.moved(e, 0, -5), DARK[3]); s.part(s.moved(e, 0, -5), DARK[1], (s.lit(s.moved(e, 0, -5), 2, 2), DARK[2]))
    s.fill(s.poly(on(at, 0, D, 184, 13, 3)), LEAF[0]); return s


def disc():
    """The record, 180 x 92, its middle at (90, 45)."""
    s = Sheet(180, 92); at = s.iso(90, 45); m = s.poly(on(at, 2, 0, 0, 0, 60)); s.part(m | s.moved(m, 0, 2), DARK[3]); s.part(m, DARK[4])
    for r in (55, 50, 46, 41, 36, 32, 27): q = s.poly(on(at, 2, 0, 0, 0, r)); s.fill(grown(q) & ~q, DARK[3] if r % 5 else DARK[2])
    for a in (150, 330):
        t = [np.radians(a - 11), np.radians(a + 11)]; w = s.poly([at(0, 0), *[at(np.cos(u) * 80, np.sin(u) * 80) for u in t]]) & m; s.fill(w, DARK[2]); n = s.poly([at(0, 0), *[at(np.cos(u) * 80, np.sin(u) * 80) for u in (np.radians(a - 4), np.radians(a + 4))]]) & m; s.fill(n, DARK[1])
    return s


def label(step):
    """The paper in the middle of the record in sixteen positions, 64 x 34, its middle at (32, 16). The program gives it its colour."""
    s = Sheet(64, 34); at = s.iso(32, 16); m = s.poly(on(at, 2, 0, 0, 0, 21)); a = np.radians(step * 22.500); q = lambda l, d: at(np.cos(a) * l - np.sin(a) * d, np.sin(a) * l + np.cos(a) * d); s.part(m, WHITE[1], (s.poly([at(0, 0), *[at(np.cos(a + t) * 40, np.sin(a + t) * 40) for t in np.linspace(-.6, .6, 9)]]), WHITE[3]), (s.poly([at(0, 0), *[at(np.cos(a + np.pi + t) * 40, np.sin(a + np.pi + t) * 40) for t in np.linspace(-.6, .6, 9)]]), WHITE[2]))
    o = s.poly(on(at, 2, 0, 0, 0, 9)); s.fill(grown(o) & ~o, WHITE[3]); s.part(s.oval(32, 16, 2, 1.300), WHITE[0]); return s


ARM = (92, 97, 102, 107, 113, 117, 121, 125, 129, 133, 137, 141, 145)


def arm(step):
    """The arm: 0 beside the record, 1 to 3 on its way, 4 to 12 from its edge to its middle; 200 x 116, its joint at (160, 30)."""
    s = Sheet(200, 116); x0, y0 = 160, 30; at = s.iso(x0, y0); down = step >= 4; a = np.radians(ARM[step]); L = 104 if down else 100; e = at(np.cos(a) * L, np.sin(a) * L, 2 if down else 6); k = at(np.cos(a) * (L - 18), np.sin(a) * (L - 18), 5 if down else 8)
    s.part(s.tube([at(-np.cos(a) * 14, -np.sin(a) * 14, 12), (x0, y0 - 12)], 6, 4), DARK[2]); s.part(s.oval(x0, y0 - 6, 8, 5) | s.rect(x0 - 8, y0 - 11, 16, 6) | s.oval(x0, y0 - 11, 8, 5), STEEL[2]); s.part(s.oval(x0, y0 - 11, 8, 5), STEEL[1], (s.lit(s.oval(x0, y0 - 11, 8, 5), 2, 1), STEEL[2]))
    t = s.tube([(x0, y0 - 13), k], 2.2, 2); s.part(t, WHITE[1], (s.lit(t, 1, 2), WHITE[3])); h = s.tube([k, e], 4, 4.5); s.part(h, RED[1], (s.lit(h, 2, 2), RED[2])); return s


def town(near, lit=False):
    """The houses at the edge of the sky, 304 x 84, white: the program colours them. lit: their windows only."""
    s = Sheet(304, 84, WHITE[0]); z = random.Random(11 if near else 4); x = -6; m = np.zeros((84, 304), bool); win = m.copy()
    while x < 304:
        w = z.randrange(20, 44); h = z.randrange(16, 40) if near else z.randrange(34, 74); m |= s.rect(x, 84 - h, w, h); k = z.random()
        if k < .3: m |= s.poly([(x, 84 - h), (x + w / 2, 84 - h - 9), (x + w, 84 - h)])
        elif k < .5: m |= s.rect(x + w * .3, 84 - h - 6, w * .3, 6)
        elif k < .7: m |= s.rect(x + w * .6, 84 - h - 12, 1.500, 12)
        for yy in range(84 - h + 6, 78, 8):
            for xx in range(x + 5, x + w - 5, 8): win |= s.rect(xx, yy, 3, 4) if z.random() < (.45 if near else .3) else win
        x += w + (z.randrange(0, 5) if near else -z.randrange(0, 6))
    s.fill(win & m if lit else m, WHITE[0]); return s


# ---- fog: long thin veils without any outline, three weak layers with soft borders, so that they take on the colours of what lies below. They are kept lying level; over the ground the program lets them lean like
# everything there, one pixel down for two to the side
class Veil:
    def __init__(self, seed, long, high): self.seed, self.long, self.high = seed, long, high

    def drawn(self, scale):
        z = random.Random(self.seed); w, h = round(self.long * scale), round(self.high * scale); x = (np.arange(w) + .5) / w; y = (np.arange(h) + .5)[:, None]; a = np.zeros((h, w), np.float32)
        def wave(n, low): return sum(np.sin(6.2832 * (f * x + z.random())) * q for f, q in ((low * z.uniform(.8, 1.2) * 1.9 ** i, .52 * .62 ** i) for i in range(n)))
        mid = h * (.5 + .05 * wave(2, 1.0)); soft = 9 * scale
        def lens(a0, a1, at, thick, power=.62):  # from a0 to a1 of the length, thinner towards both ends, each edge with slow waves of its own
            u = np.clip((x - a0) / (a1 - a0), 0, 1); e = (4 * u * (1 - u)) ** power * thick * h; c = mid + at * h; up, low = c - e * (1 + .30 * wave(3, 1.6)), c + e * (.8 + .24 * wave(3, 1.3)); f = lambda d: (lambda q: q * q * (3 - 2 * q))(np.clip(d / soft, 0, 1)); return f(y - up) * f(low - y)
        a = .38 * np.maximum(lens(0, 1, 0, .40), lens(.42, .98, .20, .22)) + .34 * lens(.07, .93, -.02, .29) + .28 * lens(.2, .82, .0, .18)
        return np.dstack([np.full((h, w, 3), 255, np.uint8), np.round(a * 255).astype(np.uint8)])


JOBS = {"veil0": lambda: Veil(71, 980, 190), "veil1": lambda: Veil(72, 760, 150), "veil2": lambda: Veil(73, 1180, 230), "machine": machine, "glass": glass, "player": player, "disc": disc, **{f"pile{i}": (lambda i=i: pile(i)) for i in range(3)}, **{f"crank{i}": (lambda i=i: crank(i)) for i in range(8)}, **{f"label{i}": (lambda i=i: label(i)) for i in range(16)}, **{f"arm{i}": (lambda i=i: arm(i)) for i in range(13)}, "town0": lambda: town(False), "town1": lambda: town(True), "town0_lit": lambda: town(False, True), "town1_lit": lambda: town(True, True)}
