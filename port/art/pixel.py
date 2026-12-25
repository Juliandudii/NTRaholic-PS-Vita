"""The drawings made of square pixels: buttons, stick and D-pad in the look of the game's own pixel keys (four screen pixels per
cell, one colour, a gap around the face and a rim below). `python pixel.py out` writes PNG files."""
import os, sys
import numpy as np
from PIL import Image

PINK, WHITE, BLACK = (219, 110, 145), (255, 255, 255), (0, 0, 0)


def grid(w, h): y, x = np.mgrid[0:h, 0:w]; return x + .5, y + .5
def disc(w, h, cx, cy, r): x, y = grid(w, h); return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
def box(w, h, x0, y0, x1, y1): m = np.zeros((h, w), bool); m[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True; return m
def shift(m, dx, dy): o = np.zeros_like(m); h, w = m.shape; o[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = m[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]; return o
def grow(m): return m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
def grow8(m): return grow(m) | shift(m, 1, 1) | shift(m, -1, 1) | shift(m, 1, -1) | shift(m, -1, -1)


def text(rows, w, h, x, y):  # a small drawing, '#' is set
    m = np.zeros((h, w), bool)
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c == "#": m[y + j, x + i] = True
    return m


L_ = ["##....", "##....", "##....", "##....", "##....", "##....", "##....", "######", "######"]
R_ = ["#####.", "######", "##..##", "##..##", "#####.", "####..", "##.##.", "##..##", "##..##"]
TRI = {"up": ["..#..", ".###.", "#####"], "down": ["#####", ".###.", "..#.."], "left": ["..#", ".##", "###", ".##", "..#"], "right": ["#..", "##.", "###", "##.", "#.."]}


def key(face, sym, drop=3):
    """face with a symbol cut out of it, one cell of gap around it, then the rim: thin at the sides, thicker below, none on top"""
    gap = grow(face); body = grow(grow8(face)); full = body.copy()
    for d in range(1, drop + 1): full |= shift(body, 0, d)
    full[:np.where(face.any(1))[0][0]] = False
    return (full & ~gap) | (face & ~sym)


def symbol(kind, w, h, cx, cy):
    x, y = grid(w, h); dx, dy = x - cx, y - cy
    if kind == "cross": return ((np.abs(dx - dy) <= 1.1) | (np.abs(dx + dy) <= 1.1)) & (np.abs(dx) < 5) & (np.abs(dy) < 5)
    if kind == "circle": r = np.hypot(dx, dy); return (r <= 6.1) & (r >= 4.1)
    if kind == "square": return (np.maximum(abs(dx), abs(dy)) < 5) & (np.maximum(abs(dx), abs(dy)) > 3)
    rows = ["......##......", "......##......", ".....####.....", ".....####.....", "....##..##....", "....##..##....", "...##....##...", "...##....##...", "..##......##..", "..##########..", ".############."]
    return text(rows, w, h, int(cx) - 7, int(cy) - 7)


def button(kind):  # 24x26 cells
    w, h = 24, 26
    return key(disc(w, h, 12, 10, 10), symbol(kind, w, h, 12, 10))


def dpad():  # 28x30
    w, h = 28, 30; f = box(w, h, 10, 0, 18, 24) | box(w, h, 2, 8, 26, 16)
    s = text(["...##...", "..####..", ".######."], w, h, 10, 2) | text([".######.", "..####..", "...##..."], w, h, 10, 19)
    s |= text(["..#", ".##", "###", "###", ".##", "..#"], w, h, 4, 9) | text(["#..", "##.", "###", "###", "##.", "#.."], w, h, 21, 9)
    return key(f, s)


def stick():  # 28x30: a round stick with an L, a ring around it and four small arrows
    w, h = 28, 30; f = disc(w, h, 14, 13, 7.6); m = f & ~text(L_, w, h, 11, 9)
    r = np.hypot(grid(w, h)[0] - 14, grid(w, h)[1] - 13); m |= (r <= 11.2) & (r >= 9.6)
    for dy in (1, 2, 3): m |= shift((r <= 11.2) & (r >= 9.6), 0, dy) & (grid(w, h)[1] > 13) & (r > 9.6)
    return m


ARROW = ["....##....", "...####...", "..######..", ".##.##.##.", "##..##..##", "....##....", "....##....", "....##....", "....##...."]


def direction(d):  # 20x20: one of the four pieces of the D-pad, pointed towards its middle, with a big arrow
    w = h = 20; x, y = grid(w, h); a = np.array([[c == "#" for c in r] for r in ARROW]); lo, hi = 2, 18
    if d in ("up", "down"):
        f = (x > lo) & (x < hi) & (y < 15); t = y if d == "up" else 15 - y                      # t: distance from the outer edge
        f &= np.abs(x - 10) < 8 + np.minimum(0, 9.5 - t) * 1.25
        a = a if d == "up" else a[::-1]; px, py = 5, (2 if d == "up" else 4)
    else:
        f = (x > lo) & (x < hi) & (y < 15); t = x - lo if d == "left" else hi - x
        f &= np.abs(y - 7.5) < 7.5 + np.minimum(0, 10.5 - t) * 1.25
        a = np.rot90(a, 1 if d == "left" else 3); px, py = (4 if d == "left" else 7), 2
    s = np.zeros((h, w), bool); hh, ww = a.shape; py = py if d in ("up", "down") else 7 - hh // 2; s[py:py + hh, px:px + ww] = a
    return key(f, s, 2)


def shoulders():  # 34x48: R above with an arrow up, L below with an arrow down (loosen and tighten)
    w, h = 34, 48; m = np.zeros((h, w), bool)
    def shoulder(y, right):
        f = box(w, h, 4, y, 30, y + 15); x, yy = grid(w, h)
        c = (22, y + 8) if right else (12, y + 8); corner = (x > c[0]) if right else (x < c[0])
        f &= ~(corner & (yy < c[1]) & (np.hypot(x - c[0], yy - c[1]) > 8.2)); return f & grow8(~f)
    m |= shoulder(7, True) | text(R_, w, h, 14, 10) | shoulder(26, False) | text(L_, w, h, 14, 29)
    m |= text(["...##...", "..####..", ".##..##.", "##....##"], w, h, 13, 1) | text(["##....##", ".##..##.", "..####..", "...##..."], w, h, 13, 43)
    return m


JOBS = {"px_" + k: (button(k), WHITE, 4) for k in ("cross", "circle", "triangle")}
JOBS.update({"pk_cross": (button("cross"), PINK, 4), "pk_circle": (button("circle"), PINK, 4), "pk_dpad": (dpad(), PINK, 4), "pk_stick": (stick(), PINK, 4), "px_shoulders": (shoulders(), BLACK, 4)})
JOBS.update({"pk_" + d: (direction(d), PINK, 4) for d in TRI})

# the keys of the port on the ride's page (two screen pixels per cell) and under the thumbs (three), with their signs
HAND = ["....##......", "....##......", "....##......", "....##.##...", "....##.##.#.", ".##.##.##.##", ".##.########", "..##########", "..#########.", "...########.", "...#######..", "....######.."]
FAST = ["##...##....", "###..###...", "####.####..", "##########.", "###########", "##########.", "####.####..", "###..###...", "##...##...."]
DIAL = ["....#####....", "..##..#..##..", ".#.........#.", ".#.#.....#.#.", "#....#......#", "#.....#.....#", "#.....##....#", "##....##...##", "#############"]
DOWN = [".#########.", ".#########.", "..#######..", "...#####...", "....###....", ".....#....."]
SIGNS = {"tap": HAND, "fast": FAST, "speed": DIAL, "l": L_, "r": R_, "down": DOWN, "up": DOWN[::-1], "left": ["".join(r[y] for r in DOWN[::-1]) for y in range(11)], "right": ["".join(r[y] for r in DOWN) for y in range(11)]}


def sign_key(rows): w, h = 24, 26; a = np.array([[c == "#" for c in r] for r in rows]); return key(disc(w, h, 12, 10, 10), text(rows, w, h, 12 - a.shape[1] // 2, 10 - a.shape[0] // 2))


def round_key(r, face, low, rim):  # in full colours: the pen, the face with a darker lower edge, the rim below
    w, h = 2 * r + 4, 2 * r + 7; c = r + 2; f = disc(w, h, c, c, r); b = f | shift(f, 0, 1) | shift(f, 0, 2) | shift(f, 0, 3); a = np.zeros((h, w, 4), np.uint8)
    a[grow(b)] = (*PEN, 255); a[b] = (*rim, 255); a[f] = (*face, 255); a[f & ~shift(f, 0, -2)] = (*low, 255); return a


PEN = (34, 32, 52); JOBS.update({"kx_" + k: (sign_key(v), WHITE, 2) for k, v in SIGNS.items()}); JOBS.update({"kx_" + k: (button(k), WHITE, 2) for k in ("cross", "circle", "triangle", "square")})
JOBS.update({"ks_" + k: (np.array([[c == "#" for c in r] for r in v]), PEN, 3) for k, v in SIGNS.items()}); JOBS.update({"ks_" + k: (symbol(k, 24, 26, 12, 10)[3:17, 5:19], PEN, 3) for k in ("cross", "circle", "triangle", "square")}); FULL = {f"key_{n}{e}": round_key(r, *c) for n, r in (("big", 16), ("small", 12)) for e, c in (("", ((241, 241, 246), (197, 199, 210), (157, 157, 170))), ("_lit", ((234, 150, 186), (205, 105, 150), (150, 66, 108))))}

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n, (m, c, k) in JOBS.items():
        a = np.zeros(m.shape + (4,), np.uint8); a[..., :3] = c; a[..., 3] = m * 255
        Image.fromarray(a.repeat(k, 0).repeat(k, 1)).save(os.path.join(out, n + ".png"))
    for n, a in FULL.items(): Image.fromarray(a.repeat(3, 0).repeat(3, 1)).save(os.path.join(out, n + ".png"))
    print(len(JOBS) + len(FULL), "pixel drawings")
