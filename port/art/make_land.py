"""Builds tailor/land.pack: what lies around the rooms, painted in their own perspective (land.py, yard.py, block.py, market.py, inn.py).

A painted place is kept in several sizes, each two thirds of the one before, and each size is cut into squares. A square holds one picture of
numbers and the colours for every look of the place: morning, afternoon, evening and night around the flat, evening and midnight around the night market, one for the inn, where it is always night.
Places that share squares (the flat and its balcony, the inn with and without its roof) lie one behind the other: the program keeps only those of the present place in memory. Where the game's own walls and floors cover it completely there is no square at all; which parts
those are comes from hidden.npz (only a mask, see hidden() below).

    python make_land.py [places ...]      (without names: all of them; finished pieces are taken from LAND_CACHE, a folder)
"""
import hashlib
import os
import re
import struct
import sys
import time
import zlib
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "converter")]
import lz4.block
import pictures
import land

SIZE, STEP, PART = 256, 254, land.PART                            # a square's pixels, how far it is to the next one (one pixel on every side is there for smooth borders), and world pixels redrawn at a time
CACHE = os.environ.get("LAND_CACHE", "")


class World:
    """painted: the world pixels that are painted (left, top, right, bottom; multiples of PART). middle: where the middle of the picture may be. at, unit: the scene's place of the world's zero and
    the size of a world pixel there. normal, near, far: half the height of the camera's picture in scene units. sizes: which of the powers of 2/3 are kept, 1 = the sprites' own size, 0 = 1.5 times as large. looks: how many there are; times: which one belongs to each of the four times of day. outline: what the house hides (see strips()), floor: the height that lies at the world's zero."""
    def __init__(self, scene, paint, tones, painted, middle, at, unit, near, far, sizes, looks=4, times=(0, 1, 2, 3), outline=None, floor=0):
        self.scene, self.paint, self.tones, self.painted, self.middle, self.at, self.unit, self.near, self.far, self.sizes, self.looks, self.times, self.outline, self.floor = scene, paint, tones, painted, middle, at, unit, near, far, sizes, looks, times, outline, floor


GROUND = set("lawn lawn_l lawn_d sand sand_d road road_l road_d line walk walk_d kerb kerb_d con con_d soil gravel gravel_l gravel_d pave pave_l pave_d pave_j kerb_j brick brick2 brick_j walk_l walk_j line_d back back_l back_d grass grass_l grass_d water water_l water_m water_d water_e mir_a mir_b mir_c mir_w mir_v mir_k mir_n terrace terrace_l terrace_j moss_l moss_m moss_d river river_l river_m river_d river_e hot hot_l hot_d hot_e pad".split()); CELL = 16


def ground(px, t, rim):
    """Where rain can land: one bit for CELL x CELL world pixels, set if hardly anything stands there."""
    ok = np.zeros(len(t.table), bool); ok[[i for n, i in t.names.items() if re.sub(r"_[s1-6]$", "", re.split(r"[@|]", n)[0]) in GROUND]] = True; m = ok[px[rim:-rim, rim:-rim]]; h, w = m.shape[0] // CELL, m.shape[1] // CELL
    share = m[:h * CELL, :w * CELL].reshape(h, CELL, w, CELL).mean((1, 3)); return share > .85


def strips(world):
    if not world.outline:
        return [], -1e9, []
    at = lambda p: ((p[0] - p[1]) * land.ALONG, (p[0] + p[1]) * land.DOWN - (p[2] - world.floor) * land.UP); s, foot, *line = world.outline(); out = []
    for x0, x1, top, low in s:
        v = [x0, x1]
        for a, b in (map(at, top), map(at, low)): v += [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for x in (x0, x1)]
        out.append(v)
    f = at(foot); return out, f[1] - f[0] / 2, [at(p) for p in line[0]] if line else edge(out)


def edge(strips):
    """The line where the house meets what lies around it: down its left end, along its foot and up its right end (not along the roof)."""
    return [(s[0], s[2]) for s in strips[:1]] + [(s[0], s[4]) for s in strips[:1]] + [(s[1], s[5]) for s in strips] + [(s[1], s[3]) for s in strips[-1:]]


def density(world, size):
    return 270 / size * world.unit                                # pixels of the screen for one of the world


def reduced(v, most=256):
    """Numbers and colours of n points with m channels each (float): at most `most` colours, those that occur most stay exact."""
    u, back, count = np.unique(np.round(v).astype(np.int16), axis=0, return_inverse=True, return_counts=True); back = back.reshape(-1)
    if len(u) <= most:
        return u.astype(np.float32), back.astype(np.uint8)
    f = u.astype(np.float32); w = count.astype(np.float32) ** .75; boxes = [np.arange(len(u))]; value = []
    def spread(i): q = f[i]; m = np.average(q, 0, w[i]); d = q - m; c = (d * w[i][:, None]).T @ d; return float(np.trace(c)), c, m
    value = [spread(boxes[0])]
    while len(boxes) < most:
        k = int(np.argmax([x[0] for x in value])); i = boxes[k]; t, c, m = value[k]
        if t <= 0 or len(i) < 2: break
        axis = np.linalg.eigh(c)[1][:, -1]; s = (f[i] - m) @ axis; a, b = i[s > 0], i[s <= 0]
        if not len(a) or not len(b): o = np.argsort(s); a, b = i[o[:len(i) // 2]], i[o[len(i) // 2:]]
        boxes[k] = a; value[k] = spread(a); boxes.append(b); value.append(spread(b))
    p = np.stack([np.average(f[i], 0, w[i]) for i in boxes]); at = None
    for _ in range(4):
        d = (f * f).sum(1)[:, None] - 2 * f @ p.T + (p * p).sum(1)[None]; at = d.argmin(1); W = np.bincount(at, w, len(p)); ok = W > 0
        for c in range(f.shape[1]): p[ok, c] = np.bincount(at, w * f[:, c], len(p))[ok] / W[ok]
    big = np.argsort(-count)[:40]; p[at[big]] = f[big]; d = (f * f).sum(1)[:, None] - 2 * f @ p.T + (p * p).sum(1)[None]; at = d.argmin(1); return p, at[back].astype(np.uint8)


def one_part(a):
    """A piece of PART x PART world pixels in one of the sizes; from the cache if it was made before."""
    px, tones, n, rim = a; name = ""
    if CACHE:
        h = hashlib.sha1(px.tobytes()); h.update(np.array(tones.table, np.float32).tobytes()); h.update(repr((n, rim, px.shape, "3")).encode()); name = os.path.join(CACHE, h.hexdigest() + ".npy")
        if os.path.exists(name):
            return np.load(name)
    r = np.clip(land.shrunk(px, tones, n, n, rim) + .5, 0, 255).astype(np.uint8)
    if name:
        np.save(name + f".{os.getpid()}.npy", r); os.replace(name + f".{os.getpid()}.npy", name)
    return r


def one_square(a):
    """looks x SIZE x SIZE x 3 -> the packed square: for every look 256 reds, greens and blues, then the numbers, the lowest row first. It gets as few colours as nobody can tell from all of them."""
    n = a.shape[0]; v = a[:, ::-1].transpose(1, 2, 0, 3).reshape(-1, 3 * n)
    for most in (32, 48, 64, 96, 128, 192, 256):
        p, at = reduced(v, most); d = p[at] - v; rms, seen = float(np.sqrt((d * d).mean())), float((np.abs(d).max(1) > 10).mean())
        if rms < .9 and seen < .004: break
    order = np.argsort(p.sum(1), kind="stable"); back = np.empty(len(p), np.uint8); back[order] = np.arange(len(p)); p, at = p[order], back[at]; pal = np.zeros((n, 3, 256), np.uint8); pal[:, :, :len(p)] = np.clip(p + .5, 0, 255).astype(np.uint8).reshape(len(p), n, 3).transpose(1, 2, 0)
    raw = pal.tobytes() * (2 if n == 1 else 1) + at.tobytes(); return lz4.block.compress(raw, mode="high_compression", compression=12, store_size=False), len(raw), rms, len(p)


def hidden(world, box, k):
    """Whether the game's own picture of the place covers these world pixels completely, whatever the time."""
    f = os.path.join(HERE, "hidden.npz")
    if not os.path.exists(f):
        return False
    z = np.load(f); m = z.get(world.scene)
    if m is None:
        return False
    x, y, s = [int(v) for v in z[world.scene + "_at"]]; b = [int(np.floor((box[0] - x) / s)), int(np.floor((box[1] - y) / s)), int(np.ceil((box[2] - x) / s)), int(np.ceil((box[3] - y) / s))]  # the mask: one value for s x s pixels
    return b[0] >= 0 and b[1] >= 0 and b[2] <= m.shape[1] and b[3] <= m.shape[0] and bool(m[b[1]:b[3], b[0]:b[2]].all())


def build(world, pool, table, blocks, known):
    t0 = time.time(); P = world.painted; rim = 8; t = world.tones(); px = world.paint((P[0] - rim, P[1] - rim, P[2] + rim, P[3] + rim), 1.0, t).px[:P[3] - P[1] + 2 * rim, :P[2] - P[0] + 2 * rim]; print(f"{world.scene}: {px.shape[1]} x {px.shape[0]} painted, {len(np.unique(px))} of {len(t.table)} tones, {time.time() - t0:.0f} s"); out = []; worst = 0; total = 0
    dmin, dmax = density(world, world.far), density(world, world.near)
    for lv in world.sizes:
        k = 1.5 * (2 / 3) ** lv; n = round(PART * k); low = max(dmin, k / 1.5 * 1.04 if lv < world.sizes[-1] else 0); C = world.middle; N = [max(P[0], C[0] - 480 / low), max(P[1], C[1] - 272 / low), min(P[2], C[2] + 480 / low), min(P[3], C[3] + 272 / low)]
        sx, sy = (int(np.floor(N[i] * k / STEP)) * STEP - round(P[i] * k) for i in (0, 1)); W, H = int(np.ceil(((N[2] - P[0]) * k - sx) / STEP)), int(np.ceil(((N[3] - P[1]) * k - sy) / STEP)); fw, fh = round((P[2] - P[0]) * k), round((P[3] - P[1]) * k)   # the squares begin at stored pixel sx, sy of the painted part; counted from the world's zero that is a multiple of STEP, so that places in the same world can share them
        cells = np.full((H, W), 0xffff, np.uint16); need = []; parts = set()
        for j in range(H):
            for i in range(W):
                a, b = sx + i * STEP, sy + j * STEP; box = [P[0] + (a - 1) / k, P[1] + (b - 1) / k, P[0] + (a + STEP + 1) / k, P[1] + (b + STEP + 1) / k]
                if a >= fw or b >= fh or hidden(world, box, k): continue
                need.append((i, j))
                for u in range(max(0, a - 1) // n, min(fw - 1, a + STEP) // n + 1): [parts.add((u, v)) for v in range(max(0, b - 1) // n, min(fh - 1, b + STEP) // n + 1)]
        order = sorted(parts, key=lambda q: (q[1], q[0])); jobs = ((px[v * PART:(v + 1) * PART + 2 * rim, u * PART:(u + 1) * PART + 2 * rim], t, n, rim) for u, v in order); have = {q: r[:world.looks] for q, r in zip(order, pool.imap(one_part, jobs, 2))}
        def square(c):
            i, j = c; ax, ay = sx + i * STEP - 1, sy + j * STEP - 1; o = np.zeros((world.looks, SIZE, SIZE, 3), np.uint8); X, Y = np.clip(np.arange(ax, ax + SIZE), 0, fw - 1), np.clip(np.arange(ay, ay + SIZE), 0, fh - 1)
            for u in np.unique(X // n):
                for v in np.unique(Y // n): mx, my = np.nonzero(X // n == u)[0], np.nonzero(Y // n == v)[0]; o[:, my[0]:my[-1] + 1, mx[0]:mx[-1] + 1] = have[(int(u), int(v))][:, (Y[my] - v * n)[:, None], (X[mx] - u * n)[None]]
            return o
        fresh = 0; bytes_ = 0; many = []
        for c, (data, size, rms, colours) in zip(need, pool.imap(one_square, (square(c) for c in need), 4)):
            key = hashlib.sha1(data).digest(); worst = max(worst, rms); many.append(colours)
            if key not in known:
                known[key] = len(blocks); number = len(blocks); blocks.append(data); fresh += 1; bytes_ += len(data)
                for l in range(world.looks): table.append((zlib.crc32(b"land"), number * 4 + l, 64, SIZE, SIZE, max(2, world.looks), l, SIZE, SIZE, SIZE, SIZE, pictures.PAL8, 1, 1, len(data), size, number))
            cells[c[1], c[0]] = known[key]
        total += bytes_; out.append((k, P[0] + sx / k, P[1] + sy / k, W, H, cells)); print(f"  size {k:.3f}: {W} x {H} squares, {len(need)} seen, {fresh} new, {bytes_ >> 10} KB, {np.mean(many):.0f} colours, {time.time() - t0:.0f} s")
    mean = [int(v) for v in np.bincount(px[::8, ::8].reshape(-1), minlength=len(t.table)).argsort()[-1:]]; whole = [np.average(t.colours(l), 0, np.bincount(px[::8, ::8].reshape(-1), minlength=len(t.table))) for l in range(world.looks)]; flat = [int(c[0]) | int(c[1]) << 8 | int(c[2]) << 16 | 255 << 24 for c in whole]; print(f"  {total >> 10} KB, the worst square {worst:.2f} steps off on average")
    return world, out, (flat * 4)[:4], ground(px, t, rim)


def worlds():
    import block, inn, market
    def ryokan(name, closed): return World(name, lambda b, k, t: inn.draw(b, k, t, closed), inn.tones, (-4374, -2430, 2916, 3888), (-2300, -900, 1000, 2750), inn.AT[:2], inn.AT[2], 1.5, 18, (0, 1, 2, 3, 4, 5), looks=1, times=(0, 0, 0, 0), outline=lambda: inn.outline(closed), floor=inn.FLOOR)
    return [World("home", lambda b, k, t: block.draw(b, k, True, t), block.tones, (-1458, -2430, 4860, 1944), (-139, -1367, 3424, 926), (-16.889, -3.467), .015, 1.5, 18, (0, 1, 2, 3, 4), outline=lambda: block.outline(True), floor=300),
            World("balcony", lambda b, k, t: block.draw(b, k, False, t), block.tones, (-3402, -2430, 5346, 2430), (0, -553, 2001, 869), (-6.92, -.445), .01, 1.5, 18, (0, 1, 2, 3, 4, 5), outline=lambda: block.outline(False), floor=300),
            World("market", market.draw, market.tones, (-2916, -972, 3888, 3402), (-1850, -250, 2850, 2450), market.AT[:2], market.AT[2], 1.5, 9, (0, 1, 2, 3, 4), looks=2, times=(1, 1, 0, 1)), ryokan("inn", False), ryokan("bath", True)]


def main():
    names = sys.argv[1:]; done = []; table, blocks, known = [], [], {}
    if CACHE: os.makedirs(CACHE, exist_ok=True)
    with Pool(4) as pool:
        for w in worlds():
            if not names or w.scene in names: done.append(build(w, pool, table, blocks, known))
    cells = []; at = 0; body = b""; bits = b""                                  # what the program has to know about the places
    for w, sizes, flat, open_ in done:
        body += struct.pack("<16s2ff4f4f2f4B4II", w.scene.encode(), *w.at, w.unit, *w.painted, *w.middle, w.near, w.far, *w.times, *flat, len(sizes))
        for k, x, y, W, H, c in sizes: body += struct.pack("<fffIII", k, x, y, W, H, at); cells.append(c.reshape(-1)); at += c.size
        house, foot, line = strips(w); body += struct.pack("<fI", foot, len(house)) + b"".join(struct.pack("<6f", *v) for v in house); body += struct.pack("<I", len(line)) + b"".join(struct.pack("<2f", *v) for v in line) + struct.pack("<IIII", CELL, open_.shape[1], open_.shape[0], len(bits) * 8); bits += np.packbits(open_.reshape(-1), bitorder="little").tobytes()
    info = b"LAND" + struct.pack("<III", 3, len(done), at) + body + np.concatenate(cells).astype("<u2").tobytes() + bits; rows = [(*r[:-1], offs) for r, offs in zip(table, [0] * len(table))]; starts = np.cumsum([0] + [len(b) for b in blocks]); rows = [(*r[:-1], int(starts[r[-1]])) for r in table]
    rows.append((zlib.crc32(b"land"), -1, 0, 1, 1, 0, 0, 1, 1, 1, 1, 255, 0, 0, len(info), len(info), int(starts[-1]))); rows.sort(key=lambda r: r[1])
    out = os.path.join(HERE, "..", "tailor", "land.pack"); pictures.write_pack(out, rows, blocks + [info]); print(f"land.pack: {len(blocks)} squares, {os.path.getsize(out) >> 10} KB")


if __name__ == "__main__":
    main()
