"""Close views of the low wooden board at the wall of the room, for the pages that show a thing standing on it: the record player with
a row of records, and the bank's pig with its coins. In each picture everything has one scale and lies in the view of the game's rooms:
the board runs along the wall, down to the right, and what stands on it stands along it."""
from props import *
import solid
from solid import View, egg, limb, bent, drum, joined, placed, turned, calm, flat
from cat import cut, paint

BOARD = WOOD                                                     # top in the light, top, front, front in the shade


def board(w, h, back, front, thick, seams=(), sun=()):
    """back, front: at which height the edges of its top cross the left side of the picture. thick: of the board; what is under it lies further back."""
    s = Sheet(w, h); b, f = s.Y - s.X / 2 - back, s.Y - s.X / 2 - front; s.fill(b < 0, WALL[1]); top = (b >= 0) & (f < 0); s.fill(top, BOARD[1])
    for a, e in sun: d = s.Y + s.X / 2; s.fill(top & (d >= a) & (d < e), BOARD[0])  # light from the window falls across it
    s.fill(f >= 0, BOARD[2]); s.fill(f >= thick, BOARD[3]); s.fill((f >= thick) & (f < thick + 5), DARK[3])
    for k in seams: s.fill((np.abs(s.X - k) < 1) & (f >= thick), DARK[3])  # between its doors
    for y in (back, front, front + thick): s.ink([(-2, y - 1), (w + 2, y + w / 2 + 1)], smooth=False)
    return s


def grain(s, lines, back):
    """Short strokes along the wood: (from, to, how far below the back edge)."""
    for a, e, d in lines: s.ink([(a, back + a / 2 + d), (e, back + e / 2 + d)], BOARD[2], smooth=False)


# ---- the record player's place: 4 units are a centimetre. The player's own drawing is laid on it at (MX, MY)
MX, MY = 78, 44


def music():
    """452 x 262: the board with a row of records at its left end."""
    ox, oy = MX + 144, MY + 32; back, front = oy - ox / 2 - 24, oy - ox / 2 + 164; s = board(452, 262, back, front, 16, (120, 330), ((262, 330), (356, 384))); at = s.iso(ox, oy); grain(s, ((150, 214, 12), (330, 420, 30), (300, 372, 14), (20, 60, 168), (70, 150, 176), (396, 450, 96), (250, 330, 172), (404, 452, 60)), back)
    s.fill(s.poly([at(-3, 143), at(-3, 152), at(190, 152), at(203, 146), at(203, 0), at(196, 0), at(196, 143)]), BOARD[2])  # where the player stands, less light gets to the wood
    x0, x1, y0, y1, H = -66, -14, 2, 126, 124; s.fill(s.poly([at(x0 - 2, y1), at(x0 - 2, y1 + 9), at(x1 + 8, y1 + 9), at(x1 + 8, y0), at(x1, y0), at(x1, y1)]), BOARD[2]); m, l, r = s.box(at, x0, y0, 0, x1 - x0, y1 - y0, H, WHITE[1], WHITE[2], PINK[1])
    x = x0
    for w, c, k in ((7, RED[1], 0), (6, NAVY[1], 1), (8, WHITE[1], 2), (5, GOLD[1], 0), (7, LEAF[1], 1), (6, VIOLET[1], 2), (5, RED[2], 1), (8, PINK[1], 0)):
        a, e = x, min(x + w, x1); q = s.poly([at(a, y1, H), at(e, y1, H), at(e, y1, 0), at(a, y1, 0)]) & l; s.fill(q, c); lo, hi = ((70, 104), (84, 100), (40, 100))[k]; s.fill(s.poly([at(a + 2, y1, hi), at(e - 2, y1, hi), at(e - 2, y1, lo), at(a + 2, y1, lo)]) & q, WHITE[0] if k != 2 else DARK[2])
        t = s.poly([at(a, y0, H), at(e, y0, H), at(e, y1, H), at(a, y1, H)]) & m & ~l & ~r; s.fill(t, c if k != 2 else WHITE[0]); s.ink([at(e, y1, H), at(e, y1, 0)], inside=l, smooth=False); s.ink([at(e, y0, H), at(e, y1, H)], inside=m, smooth=False); x += w
    c = lambda y, z: at(x1, y, z); s.fill(s.poly([c(y0, H), c(y1, H), c(y1, 0), c(y0, 0)]) & r, PINK[0]); s.fill(s.poly([c(y0, 34), c(y1, 34), c(y1, 0), c(y0, 0)]) & r, PINK[1]); sun = s.poly([c(64 + np.cos(t) * 38, 66 + np.sin(t) * 38) for t in np.linspace(0, 6.2832, 40, False)]) & r; s.fill(sun, GOLD[0]); s.fill(s.poly([c(y0, 34), c(y1, 34), c(y1, 27), c(y0, 27)]) & sun, GOLD[1])
    heart = [(64, 44), (40, 68), (38, 82), (48, 90), (58, 87), (64, 79), (70, 87), (80, 90), (90, 82), (88, 68)]; s.fill(s.blob([(*c(y, z), 1) if i in (0, 5) else c(y, z) for i, (y, z) in enumerate(heart)]) & r, RED[1])  # a sleeve with a heart before the sun
    s.ink([c(y0, 0), c(y0, H), c(y1, H), c(y1, 0), c(y0, 0)], inside=m | r, smooth=False); s.at = (0, 0); return s


# ---- the pig's place: 2.35 units are a centimetre; the pig is 24 cm long, a coin 3 cm wide
K = 2.35; PIG = [rgb(c) for c in ("f8d3d4", "f0b0b8", "d98898", "a85a70")]; BX, BY = 206, 124


def bank():
    """436 x 176: the board, seen from closer."""
    s = board(436, 176, BY - BX / 2 - 58, BY - BX / 2 + 56, 13, (70,), ((268, 316), (332, 348))); grain(s, ((130, 176, 9), (300, 370, 16), (344, 430, 52), (30, 84, 78), (150, 196, 100), (262, 330, 96), (90, 130, 30)), BY - BX / 2 - 58); return s


def pig(step):
    """The pig in one piece; 1: it has just got something. Its feet stand around 0, 0, 0."""
    w, h, at = 176, 160, (88, 122); s = Sheet(w, h); k = K; e3 = lambda c, r, t=None: egg(np.array(c) * k, np.array(r) * k, t); l4 = lambda *w: limb(*[tuple(np.array(p) * k) for p in w])
    body = joined(2.6 * k, e3((-1.5, 0, 9.4), (10, 7.4, 7.2)), e3((8, 0, 10.6), (5.6, 5.6, 5.4)))
    nose = l4((12, 0, 9.6, 2.7), (14.6, 0, 9.4, 2.7)); ears = [placed(lambda p, q=q: np.maximum(egg((0, 0, 0), (1.1 * k, 2.5 * k, 3.6 * k))(p), -(p[..., 2] + 1.6 * k)), (7.6 * k, q * 3.7 * k, 15.6 * k), turned(0, 16, q * -24)) for q in (1, -1)]
    legs = [joined(.6 * k, l4((x, y, 5, 2.4), (x, y, 1.7, 2.1)), l4((x, y, 1.2, 2.25), (x, y, 1.1, 2.25))) for x, y in ((5.6, 3.6), (-7.4, 3.6), (5.6, -3.9), (-7.4, -3.9))]; tail = bent([tuple(np.array(p) * k) for p in ((-10.8, 0, 10.8, .75), (-12.6, .3, 11.2, .7), (-13.4, 1, 12.6, .65), (-12.4, .9, 13.8, .65), (-11.6, 0, 12.9, .6), (-12.8, -.9, 12, .55), (-14.6, -1, 12.6, .5))], 40)
    v = View(w, h, at, [body, nose, *ears, *legs, tail], far=90 * k); x, y, z = [a / k for a in np.moveaxis(v.p, -1, 0)]
    def skin(v, m): return [(m, PIG[1], PIG[2]), (calm(m & (v.lit > .9), m, 2), PIG[0], PIG[1])]
    def snout(v, m): front = m & (v.n[..., 0] > .8); return [(m, PIG[1], PIG[2]), (calm(front, m, 1), PIG[0], PIG[1])]
    def ear(v, m): inner = m & (v.n[..., 0] > .55) & (z > 14.4) & (z < 18.4); return [(m, PIG[1], PIG[2]), (calm(inner, m, 1), PIG[2], PIG[2])]
    def hoof(v, m): return [(m, PIG[1], PIG[2]), (m & (z < 1.6), PIG[3], PIG[3])]
    paint(s, v, [skin, snout, ear, ear, hoof, hoof, hoof, hoof, skin], line=PEN, jump=1.5 * k, dark=.2)
    b = v.hit & (v.part == 0); slot = b & (z > 14) & (np.abs(y) < .55) & (x > -4) & (x < 2.6); s.fill(slot, DARK[4]); s.fill(grown(slot) & b & ~slot, PIG[2]); see = lambda q: flat(np.array(q) * k) + np.array(at)
    for q in (.95, -.95): u = see((17.2, q, 9.5)); s.fill(s.oval(u[0], u[1], 1.4, 2.2), PIG[3])
    for q in (2.5, -2.5):                                                               # its eyes, where the head's surface is
        d = np.where(b & (x > 8), np.hypot(y - q, z - 13.4), 99); u = np.unravel_index(np.argmin(d), d.shape)[::-1]
        if step: s.ink([(u[0] - 4, u[1] + 1), (u[0], u[1] - 3), (u[0] + 4, u[1] + 1)], EYES)
        else: s.fill(s.oval(u[0], u[1], 2.4, 3.6), EYES); s.fill(s.oval(u[0] - .8, u[1] - 1.6, 1, 1.1), WHITE[0])
    for q in (4.7, ): u = see((11, -q, 9.6)); s.fill(s.oval(u[0], u[1], 4, 2.4) & b, RED[0])
    return cut(s, at)


def pig_shade():
    """What it keeps the light from: on the board, under it and a little to the right."""
    w, h, at = 200, 90, (100, 44); s = Sheet(w, h, None); s.fill(s.poly([flat((x * K, y * K, 0)) + np.array(at) for x, y in ((-10.5, -6.6), (-10.5, 5.5), (-6, 7.4), (6, 7.4), (11, 5), (12, 0), (11, -5), (6, -6.8))]), BOARD[2]); return cut(s, at)


def coins(step):
    """What lies beside it: a coin or two, a pile, three piles."""
    w, h, at = 130, 90, (64, 56); s = Sheet(w, h); P = [[(0, 0, 1), (4.2, -1.4, 1)], [(0, 1, 5), (4.6, -1.6, 2), (-2, -3.6, 1)], [(-4, 1.6, 7), (.6, 1.8, 11), (5, .6, 5), (1.4, -3.6, 2), (-3.8, -3.4, 1)]][step]
    for x, y, n in sorted(P, key=lambda p: p[0] - p[1]):
        for i in range(n):
            c = flat(((x + (i * 7 % 3 - 1) * .16) * K, (y + (i * 5 % 3 - 1) * .16) * K, 0)) + np.array(at) - (0, i * 4); low, up = s.oval(c[0], c[1], 8.5, 4.3), s.oval(c[0], c[1] - 3, 8.5, 4.3); wall = low | up | s.rect(c[0] - 8.5, c[1] - 3, 17, 3); s.part(wall, GOLD[1], (s.lit(wall, 4, 0), GOLD[2])); s.part(up, GOLD[0], (s.lit(up, 2, 1), GOLD[1]))
    return cut(s, at)


def corner_():
    """The corner of the room where the capsule machine stands, 280 x 466; the machine's drawing is laid on it at (46, 70)."""
    w, h, cx, cy = 280, 466, 140, 248; s = Sheet(w, h); L, R = s.X < cx, s.X >= cx; edge = np.where(L, cy + (cx - s.X) / 2, cy + (s.X - cx) / 2); wall = s.Y < edge; s.fill(wall & L, WALL[0]); s.fill(wall & R, WALL[1]); s.fill(~wall, FLOOR[1]); k = ~wall; at = s.iso(cx, cy + 14)
    s.fill(k & (s.Y < edge + 14) & L, FLOOR[2]); d = s.Y + s.X / 2; s.fill(k & (((d > 442) & (d < 482)) | ((d > 498) & (d < 560))), FLOOR[0])
    s.fill(s.poly([at(-2, 84), at(-2, 90), at(86, 90), at(104, 78), at(104, 6), at(86, -2)]) & k, FLOOR[2])  # under the machine and to its right
    for i in range(-10, 16): y = cy + 11 + i * 22 - cx / 2; s.ink([(0, y), (w, y + w / 2)], SEAM, inside=k, smooth=False)
    for x, i in ((34, 4), (96, 6), (206, 3), (230, 6), (70, 1), (158, 8), (20, 7), (120, 9)): y = cy + 11 + i * 22 - cx / 2 + x / 2; s.ink([(x, y), (x + 22, y - 11)], SEAM, inside=k, smooth=False)  # where one plank ends and the next begins
    b = (s.Y >= edge - 11) & wall; s.fill(b & L, SKIRT[0]); s.fill(b & R, SKIRT[1])
    for q in (0, -11): s.ink([(0, cy + cx / 2 + q), (cx, cy + q), (w, cy + (w - cx) / 2 + q)], smooth=False)
    s.ink([(cx, 0), (cx, cy)], smooth=False); return s


def shell(top, r):
    """Half of a capsule as large as it is in the machine (14) or in the hand (44). The lower one is white, the program gives it its colour."""
    n = 2 * r + 6; c = r + 3; s = Sheet(n, n); m = s.oval(c, c, r, r); q = m & (s.Y < c) if top else m & (s.Y >= c - r * .12); e = max(1.2, r * .07)
    s.part(q, WHITE[1] if top else WHITE[0], (s.lit(m, r * .2, r * .2) & q, WHITE[2])); s.fill(q & ((s.Y >= c - e) if top else (s.Y < c - r * .12 + 2 * e)), WHITE[3] if top else WHITE[2]); s.fill(s.oval(c - r * .42, c - r * .5, r * .2, r * .11, -35) & q, WHITE[0])
    if not top: s.fill(s.oval(c - r * .5, c + r * .42, r * .08, r * .2, -35) & q, WHITE[0])
    return s


def ticket():
    """The scratch card, 476 x 466: what is printed on it, without its texts and without the silver; its nine fields lie at (52, 100)."""
    w, h = 476, 466; s = Sheet(w, h); m = s.rect(1, 1, w - 2, h - 2); [m.__iand__(~s.oval(x, y, 5, 5)) for x in range(14, w, 16) for y in (0, h)]; s.part(m, RED[1])  # torn off a roll: little bites along its edges
    a = np.degrees(np.arctan2(s.Y - 330, s.X - w / 2)); head = m & (s.Y < 92); s.fill(head & ((a + 720) % 12 < 6), RED[0]); s.fill(m & (s.Y >= 92), RED[1]); s.fill(m & (s.Y > 414), RED[2]); s.fill(m & (s.X > w - 6) | m & (s.Y > h - 12), RED[2])
    for y, t in ((91, 2), (413, 2)): s.fill(m & (s.Y >= y) & (s.Y < y + t), RED[3])
    def frame(x, y, ww, hh, c, t):                                                    # corners in steps, like the game's windows
        o = s.rect(x, y, ww, hh) & ~s.rect(x, y, 4, 4) & ~s.rect(x + ww - 4, y, 4, 4) & ~s.rect(x, y + hh - 4, 4, 4) & ~s.rect(x + ww - 4, y + hh - 4, 4, 4); q = o.copy()
        for _ in range(t): q &= shifted(q, 1, 0) & shifted(q, -1, 0) & shifted(q, 0, 1) & shifted(q, 0, -1)
        s.fill(o & ~q, c); return o, q
    frame(9, 13, w - 18, h - 26, GOLD[1], 2)
    r = s.poly([(96, 26), (w - 96, 26), (w - 80, 50), (w - 96, 74), (96, 74), (80, 50)]); s.part(r, WHITE[0], (s.Y > 68, WHITE[2]))        # a ribbon for the title
    for q in (1, -1): X = lambda x: x if q > 0 else w - x; s.part(s.poly([(X(96), 74), (X(96), 82), (X(112), 74)]), WHITE[3])
    o, q = frame(40, 88, 396, 324, GOLD[1], 5); s.ink([(40, 92), (40, 408)], smooth=False); s.fill(o & ~q & ((s.X > 430) | (s.Y > 406)), GOLD[2]); s.fill(q, WHITE[1]); s.fill(q & (s.Y < 96), WHITE[2]); s.fill(o & ~shifted(o, 1, 0) | o & ~shifted(o, -1, 0) | o & ~shifted(o, 0, 1) | o & ~shifted(o, 0, -1), PEN)
    for i in (1, 2): s.fill(q & (np.abs(s.X - (52 + i * 124)) < 1), WHITE[2]); s.fill(q & (np.abs(s.Y - (100 + i * 100)) < 1), WHITE[2])
    s.at = (0, 0); return s


JOBS = {"tt_corner": corner_, "tt_ticket": ticket, **{f"cap_{n}{e}": (lambda t=t, r=r: shell(t, r)) for n, t in (("top", True), ("low", False)) for e, r in (("", 58), ("_s", 13))}, "tt_music": music, "tt_bank": bank, **{f"tt_pig{i}": (lambda i=i: pig(i)) for i in range(2)}, "tt_pigshade": pig_shade, **{f"tt_coins{i}": (lambda i=i: coins(i)) for i in range(3)}}
