"""Draws things the way the sprites of the game were drawn: on their pixel grid, with a dark pen one pixel wide, in two to four
flat tones without soft edges; furniture in its view from above, where a line goes one pixel down for two to the side.

Only shapes and numbers are in here, nothing of the game's own pictures. The colours were measured in them, so that new things
have the same ones as what they stand beside. A finished drawing goes through the same step as the game's sprites
(converter/redraw.py), so its lines come out equally strong and clean in every size."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "converter"))
import redraw


def rgb(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


# measured in the game's sprites: the furniture's pen and the figures' pen, then the tones of a material from light to dark
PEN, BLACK = rgb("222034"), rgb("000000")
WHITE = [rgb(c) for c in ("ffffff", "f1f1f6", "c5c7d2", "9d9daa", "6d6d7b")]
CLOTH = [rgb(c) for c in ("ffffff", "dbd7d1", "b9b4ae")]
DARK = [rgb(c) for c in ("6d6d7b", "585860", "3b3b47", "292937", "222034")]
STEEL = [rgb(c) for c in ("bac2c8", "a0abbe", "6d8096", "4a5c70", "3a4657")]
WOOD = [rgb(c) for c in ("f7cf9a", "deb580", "be9064", "8a5f45", "63453e")]
EARTH = [rgb(c) for c in ("63453e", "44333f", "433130")]
CLAY = [rgb(c) for c in ("c4776a", "aa5b52", "864243", "5e2d35")]
LEAF = [rgb(c) for c in ("7ebf53", "4d9944", "2f763e", "235846")]
HAIR = [rgb(c) for c in ("f0ac58", "b17a36", "7c5228", "251f1a")]
SKIN = [rgb(c) for c in ("f3caa9", "b08969")]
NAVY = [rgb(c) for c in ("4a5980", "393b51", "15172d")]
PINK = [rgb(c) for c in ("dca3d0", "ba75a6", "8d4f80")]
BLUE = [rgb(c) for c in ("7ca2e2", "6872c2", "4a4f94")]
RED = [rgb(c) for c in ("e0605c", "d25151", "a03a45", "6b2737")]
GOLD = [rgb(c) for c in ("f7e08a", "eab54a", "c07f2c", "7c5228")]


def curve(points, closed=True, soft=1.0, steps=14):
    """A line through all points; a point with a third value is a corner."""
    p = [np.array(q[:2], float) for q in points]; hard = [len(q) > 2 for q in points]; n = len(p); out = []
    for i in range(n if closed else n - 1):
        a, b = p[i], p[(i + 1) % n]; before = p[i - 1] if closed or i else a; after = p[(i + 2) % n] if closed or i + 2 < n else b
        u = (b - a) if hard[i] else (b - before) / 2; v = (b - a) if hard[(i + 1) % n] else (after - a) / 2; u, v = u * soft, v * soft
        for k in range(steps):
            t = k / steps; out.append((2 * t ** 3 - 3 * t ** 2 + 1) * a + (t ** 3 - 2 * t ** 2 + t) * u + (-2 * t ** 3 + 3 * t ** 2) * b + (t ** 3 - t ** 2) * v)
    if not closed:
        out.append(p[-1])
    return np.array(out)


def grown(m):
    """The area and its four neighbours."""
    o = m.copy(); o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]; return o


def shifted(m, dx, dy):
    o = np.zeros_like(m); h, w = m.shape; o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]; return o


class Sheet:
    def __init__(self, w, h, pen=PEN, k=1, room=0):
        """k: a larger drawing of the same thing: its shapes grow, the pen stays one pixel wide. room: so many pixels more on each side."""
        w, h = int(round(w * k)) + 2 * room, int(round(h * k)) + 2 * room; self.room = room; self.w, self.h, self.pen, self.k = w, h, pen, k; self.px = np.zeros((h, w, 4), np.uint8); self.last = np.zeros((h, w), bool)
        self.Y, self.X = (np.mgrid[0:h, 0:w] + .5 - room) / k

    # ---- areas
    def poly(self, points):
        m = np.zeros((self.h, self.w), bool); p = np.asarray([q[:2] for q in points], float); q = np.roll(p, -1, 0)  # points in units, k pixels each
        for (ax, ay), (bx, by) in zip(p, q):
            if ay != by:
                m ^= ((self.Y >= min(ay, by)) & (self.Y < max(ay, by))) & (self.X < ax + (self.Y - ay) * (bx - ax) / (by - ay))
        return m

    def blob(self, points, soft=1.0):
        return self.poly(curve(points, True, soft))

    def oval(self, x, y, rx, ry, turn=0):
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); u, v = self.X - x, self.Y - y; return ((u * c + v * s) / rx) ** 2 + ((v * c - u * s) / ry) ** 2 <= 1

    def tube(self, points, r0, r1, end=0.0):
        """What a round brush leaves on its way along a line, r0 thick at its beginning and r1 at its end; only from the share `end` on."""
        p = curve(points, False, steps=max(24, int(max(np.hypot(*np.subtract(a[:2], b[:2])) for a, b in zip(points, points[1:]))))); m = np.zeros((self.h, self.w), bool)
        for i, (x, y) in enumerate(p):
            t = i / (len(p) - 1)
            if t >= end:
                m |= (self.X - x) ** 2 + (self.Y - y) ** 2 <= (r0 + (r1 - r0) * t) ** 2
        return m

    def paste(self, o, x=0, y=0, pen=None):
        """Another sheet on top of this one; pen: with one line around all of it."""
        q = np.zeros_like(self.px); x, y = int(round(x * self.k)) + self.room, int(round(y * self.k)) + self.room; h, w = min(o.h, self.h - y), min(o.w, self.w - x); q[max(0, y):y + h, max(0, x):x + w] = o.px[max(0, -y):h, max(0, -x):w]; m = q[..., 3] > 0
        if pen is not None:
            self.fill(grown(m) & ~m, pen)
        self.px[m] = q[m]; return m

    def moved(self, m, dx, dy):
        return shifted(m, int(round(dx * self.k)), int(round(dy * self.k)))

    def lit(self, m, dx=2, dy=2):
        """The part of an area that lies away from the light, which comes from the upper left; with negative numbers the part towards it."""
        return m & ~self.moved(m, -dx, -dy)

    def rect(self, x, y, w, h):
        return (self.X > x) & (self.X < x + w) & (self.Y > y) & (self.Y < y + h)

    def trace(self, points, smooth=True, closed=False):
        """A line one pixel wide without doubled corners."""
        p = curve(points, closed, steps=40) if smooth and len(points) > 2 else np.array([np.asarray(points[i][:2], float) + (np.asarray(points[i + 1][:2], float) - points[i][:2]) * t for i in range(len(points) - 1) for t in np.linspace(0, 1, max(120, int(3 * self.k * np.hypot(*np.subtract(points[i + 1][:2], points[i][:2])))))])
        way = []
        for x, y in np.floor(p * self.k).astype(int) + self.room:
            if not way or way[-1] != (x, y):
                way.append((x, y))
        i = 1
        while i + 1 < len(way):
            a, b, c = way[i - 1], way[i], way[i + 1]
            if (a[0] == b[0] or a[1] == b[1]) and (c[0] == b[0] or c[1] == b[1]) and a[0] != c[0] and a[1] != c[1]:
                del way[i]
            else:
                i += 1
        m = np.zeros((self.h, self.w), bool)
        for x, y in way:
            if 0 <= x < self.w and 0 <= y < self.h:
                m[y, x] = True
        return m

    # ---- drawing
    def fill(self, m, c):
        self.px[m] = (*c, 255); return m

    def part(self, m, c, *tones, pen=None, open=None):
        """One piece: its line around it, its colour, its other tones (area, colour) inside. open: where the line is left out because it goes on into what lies below."""
        ring = grown(m) & ~m
        if open is not None:
            ring &= ~open
        if pen is not False:
            self.fill(ring, pen or self.pen)
        self.fill(m, c); self.last = m
        for area, tone in tones:
            self.fill(area & m, tone)
        return m

    def ink(self, points, c=None, inside=None, smooth=True, closed=False):
        m = self.trace(points, smooth, closed); return self.fill(m if inside is None else m & inside, c or self.pen)

    def rows(self, x, y, text, colours):
        """Pixels written out: one letter each, colours by letter."""
        x, y = x + self.room, y + self.room
        for j, row in enumerate(text.strip("\n").split("\n")):
            for i, k in enumerate(row):
                if k in colours and 0 <= y + j < self.h and 0 <= x + i < self.w:
                    self.px[y + j, x + i] = (*colours[k], 255) if colours[k] else 0

    def clear(self, m):
        self.px[m] = 0

    def cut(self):
        """Does something lie at the edge of the sheet that still needs its line there?"""
        p = self.px.astype(int); return any(((e[:, 3] > 0) & (e[:, :3].sum(1) > 200)).any() for e in (p[0], p[-1], p[:, 0], p[:, -1]))

    def trim(self):
        """Gives back the room that was not needed, the same on all four sides, so that the middle stays the middle."""
        while self.room and not (self.px[0, :, 3].any() or self.px[-1, :, 3].any() or self.px[:, 0, 3].any() or self.px[:, -1, 3].any()):
            self.px = self.px[1:-1, 1:-1]; self.w -= 2; self.h -= 2; self.room -= 1
        return self

    # ---- the view of the game's rooms: x goes down to the right, y down to the left, z up
    def iso(self, ox, oy):
        return lambda x, y, z=0: (ox + x - y, oy + (x + y) / 2 - z)

    def box(self, at, x, y, z, w, d, h, top, left, right, pen=None):
        """A box; left: the side that looks down to the left, right: the one that looks down to the right."""
        p = lambda a, b, c: at(x + a * w, y + b * d, z + c * h); body = [p(0, 0, 1), p(1, 0, 1), p(1, 0, 0), p(1, 1, 0), p(0, 1, 0), p(0, 1, 1)]
        m = self.poly(body); self.part(m, top, pen=pen); l, r = self.poly([p(0, 1, 1), p(1, 1, 1), p(1, 1, 0), p(0, 1, 0)]) & m, self.poly([p(1, 0, 1), p(1, 1, 1), p(1, 1, 0), p(1, 0, 0)]) & m; self.fill(l, left); self.fill(r, right)
        for a, b in ((p(0, 1, 1), p(1, 1, 1)), (p(1, 1, 1), p(1, 0, 1)), (p(1, 1, 1), p(1, 1, 0))):
            self.ink([a, b], pen, inside=m, smooth=False)
        return m, l, r

    # ---- the finished picture
    def image(self):
        return Image.fromarray(self.px)

    def drawn(self, scale=1.0, line=1.0, size=None):
        """As the converter would store this sprite for a place where one of its pixels is `scale` pixels large. line: how strong the pen stays at least."""
        a = self.px.astype(np.uint16); a[..., :3] = a[..., :3] * a[..., 3:] // 255; a = np.pad(a.astype(np.uint8), ((4, 4), (4, 4), (0, 0))); w, h = size or (max(1, round(self.w * scale)), max(1, round(self.h * scale)))
        o = redraw.Outlines(a, 4); side = 0
        if not o.usable:                                          # the converter takes a colour with only a few points for dirt: here it gets some more of each beside the picture, which becomes so many times as wide
            tones = np.unique(a.reshape(-1, 4), axis=0); tones = tones[tones[:, 3] > 0]; times = -(-(8 + 12 * len(tones)) // self.w); side = times * self.w; more = np.zeros((a.shape[0], side, 4), np.uint8)
            for i, c in enumerate(tones): more[6:-6, 8 + 12 * i:16 + 12 * i] = c
            o = redraw.Outlines(np.hstack([a, more]), 4)
        assert o.usable, "too many colours"; p = o.draw(w * (side // self.w + 1), h, line)[:, :w].astype(np.float32); al = np.maximum(p[..., 3:], 1); return Image.fromarray(np.dstack([np.clip(p[..., :3] * 255 / al + .5, 0, 255), p[..., 3:]]).astype(np.uint8))
