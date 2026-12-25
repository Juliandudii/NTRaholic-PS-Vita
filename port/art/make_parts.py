"""make_parts.py <textures.pack> <recordings...>: writes ../engine/figures.h, what need not be drawn of the Live2D figures.

The recordings come from the test program (PARTS=<file>): one line for each part of every figure that was shown, with the number of
the figure, of the part and of its picture, how many triangles it has, how much of the screen it covered at most, whether it was
opaque, whether it served as a mask, whether it filled the whole screen, the piece of its picture that was on the screen then, and the
places of its triangles in the picture. Two things are worked out from them and the pictures:

solidParts: parts that can hide everything below them, with the largest rectangle in which nothing is transparent, for each stored size
of the picture: in shares of the part if it consists of two triangles, which may lie in the picture at an angle, else in the picture.
The game checks whether only this rectangle is on the screen.
cutParts: flat pictures of two triangles that are mostly empty. The game divides them into squares and leaves out the empty ones.
"""
import collections, os, struct, sys
import lz4.block
import numpy as np

LAYER, POINT = .9, .00007                                       # milliseconds for a layer as large as the screen, and for a point


def pixels(pack, slot):
    """The opacity of a stored picture, and its name."""
    pid, file, w, h, x, y, cw, ch, vw, vh, kind, smooth, wrap, only, packed, size, at = struct.unpack_from("<qIHHHHHHHHBBBBIIQ", pack, 16 + 48 * slot)
    b = np.frombuffer(lz4.block.decompress(pack[at:at + packed], uncompressed_size=size), np.uint8)
    if kind == 0:
        return b[3::4].reshape(vh, vw)
    if kind == 4:
        return b.reshape(vh, vw)
    n = {5: 256, 6: 16}[kind]; pal = b[:n * 4].reshape(n, 4)[:, 3]; i = b[n * 4:]
    if kind == 6:
        i = np.stack([i >> 4, i & 15], 1).reshape(vh, -1)[:, :vw].ravel()
    return pal[i].reshape(vh, vw)


def under(a, uv):
    """The pixels under the triangles, with one pixel around them."""
    h, w = a.shape; hit = np.zeros((h, w), bool); p = uv.reshape(-1, 3, 2) * (w, h) - .5
    for t in p:
        x0, y0 = np.floor(t.min(0) - 1).astype(int); x1, y1 = np.ceil(t.max(0) + 1).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w - 1), min(y1, h - 1)
        if x1 < x0 or y1 < y0:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; area = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1]); s = 1 if area >= 0 else -1; inside = np.ones(xx.shape, bool)
        for i in range(3):
            q, r = t[i], t[(i + 1) % 3]; d = r - q; inside &= s * (d[0] * (yy - q[1]) - d[1] * (xx - q[0])) >= -1.01 * np.hypot(*d)
        hit[y0:y1 + 1, x0:x1 + 1] |= inside
    return hit


def largest(ok):
    """The largest rectangle of true cells: x0, y0, x1, y1 (behind the last one)."""
    h, w = ok.shape; up = np.zeros(w + 1, int); best = 0, (0, 0, 0, 0)
    for y in range(h):
        up[:w] = np.where(ok[y], up[:w] + 1, 0); stack = []
        for x in range(w + 1):
            start = x
            while stack and stack[-1][1] >= up[x]:
                start, n = stack.pop(); best = max(best, (n * (x - start), (start, y - n + 1, x, y + 1)))
            stack.append((start, up[x]))
    return best[1]


def corners(uv):
    """The four corners of a part of two triangles in its picture: one end of the common side, the corner of the first triangle, the other end, the corner of the second."""
    t = [tuple(p) for p in uv]; first, second = t[:3], t[3:]; both = [p for p in first if p in second]
    if len(both) != 2 or len(set(first)) != 3 or len(set(second)) != 3:
        return None
    return np.array([both[0], next(p for p in first if p not in both), both[1], next(p for p in second if p not in both)])


CELL = 4


def solid_box(a, uv, q):
    """The largest rectangle without transparent pixels, and how many of the pixels are."""
    h, w = a.shape
    if q is None:
        hit = under(a, uv); clear = hit & (a < 255); ok = hit & ~clear; count = int(clear.sum()), int(hit.sum())
    else:                                                       # a sample for every pixel, each with the four pixels that are mixed there
        c = q * (w, h); w, h = (max(CELL, int(np.ceil(np.hypot(*(c[k] - c[0]))))) for k in (1, 3)); s, t = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); at = c[0] + s[..., None] * (c[1] - c[0]) + t[..., None] * (c[3] - c[0]) - .5
        x, y = (np.floor(at[..., k]).astype(int) for k in (0, 1)); ok = np.ones((h, w), bool)
        for dy in (0, 1):
            for dx in (0, 1):
                ok &= a[np.clip(y + dy, 0, a.shape[0] - 1), np.clip(x + dx, 0, a.shape[1] - 1)] == 255
        count = int((~ok).sum()), ok.size
    ch, cw = h // CELL, w // CELL; x0, y0, x1, y1 = (v * CELL for v in largest(ok[:ch * CELL, :cw * CELL].reshape(ch, CELL, cw, CELL).all((1, 3))))
    if x1 <= x0 or y1 <= y0:
        return None, count
    grown = True
    while grown:                                                # then pixel by pixel
        grown = False
        if x0 and ok[y0:y1, x0 - 1].all():
            x0 -= 1; grown = True
        if x1 < w and ok[y0:y1, x1].all():
            x1 += 1; grown = True
        if y0 and ok[y0 - 1, x0:x1].all():
            y0 -= 1; grown = True
        if y1 < h and ok[y1, x0:x1].all():
            y1 += 1; grown = True
    return [(x0 + .5) / w, (y0 + .5) / h, (x1 - .5) / w, (y1 - .5) / h], count


def main():
    with open(sys.argv[1], "rb") as f:
        pack = f.read()
    count = struct.unpack_from("<I", pack, 8)[0]; name = [struct.unpack_from("<qI", pack, 16 + 48 * i) for i in range(count)]; versions = collections.defaultdict(list); parts = {}
    for i, k in enumerate(name):
        versions[k].append(i)
    for f in sys.argv[2:]:
        for line in open(f):
            v = line.split(); key = int(v[0]), int(v[1]); slot = int(v[2])
            if slot < 0 or slot >= count:
                continue
            most, plain, mask, fills = float(v[4]), *map(int, v[5:8]); uv = np.array(v[12:], float).reshape(-1, 2); p = parts.setdefault(key, [slot, int(v[3]), 0, 0, 0, None]); p[2] = max(p[2], most); p[3] |= mask; p[4] |= fills
            if len(uv):
                p[5] = uv
    seen = {}

    def opacity(slot):
        if slot not in seen:
            if len(seen) > 12:
                seen.pop(next(iter(seen)))
            seen[slot] = [pixels(pack, i) for i in versions[name[slot]]]
        return seen[slot]
    solid, cuts, saved, solids = [], [], 0, 0
    for (key, mesh), (slot, tris, most, mask, fills, uv) in sorted(parts.items(), key=lambda e: (e[1][0], e[0])):
        if uv is None or most < .02:
            continue
        q = corners(uv) if tris == 2 else None
        if fills:                                               # what hides everything
            print("figure %08x part %3d, picture %d, %d triangles" % (key, mesh, slot, tris)); size = 0
            for i, a in enumerate(opacity(slot)):
                box, (clear, of) = solid_box(a, uv, q)
                if box and box[2] - box[0] > .01 and box[3] - box[1] > .01:
                    solid.append((key, mesh, i, int(q is not None), *box)); size += 1; print("    size %d: %d of %d pixels not solid; solid from %.4f %.4f to %.4f %.4f" % (i, clear, of, *box))
            solids += size > 0
        if q is None:
            continue
        best = LAYER * most, 0, None, 1                         # as it is
        for n in (4, 6, 8, 12, 16, 24, 32):
            g = np.arange(n + 1) / n; s, t = np.meshgrid(g, g); low = q[0] + s[..., None] * (q[1] - q[0]) + t[..., None] * (q[2] - q[1]); high = q[0] + t[..., None] * (q[3] - q[0]) + s[..., None] * (q[2] - q[3]); at = np.where((t <= s)[..., None], low, high)
            four = np.stack([at[:-1, :-1], at[:-1, 1:], at[1:, :-1], at[1:, 1:]]); lo, hi = four.min(0), four.max(0); used = np.zeros((n, n), bool)
            for a in opacity(slot):
                h, w = a.shape; total = tables.get((slot, a.shape))
                if total is None:
                    total = np.zeros((h + 1, w + 1), np.int32); np.cumsum(np.cumsum(a > 0, 0, np.int32), 1, out=total[1:, 1:]); tables.clear() if len(tables) > 12 else None; tables[slot, a.shape] = total
                x0, x1 = (np.clip(np.floor(c * w - .5) - d, 0, w).astype(int) for c, d in ((lo[..., 0], 0), (hi[..., 0], -2))); y0, y1 = (np.clip(np.floor(c * h - .5) - d, 0, h).astype(int) for c, d in ((lo[..., 1], 0), (hi[..., 1], -2)))
                used |= total[y1, x1] - total[y0, x1] - total[y1, x0] + total[y0, x0] > 0
            points = np.zeros((n + 1, n + 1), bool); points[:-1, :-1] |= used; points[:-1, 1:] |= used; points[1:, :-1] |= used; points[1:, 1:] |= used; cost = LAYER * most * used.mean() + POINT * points.sum()
            best = min(best, (cost, n, used, used.mean()), key=lambda e: e[0])
        if best[1] and best[0] < LAYER * most - .02:
            cuts.append((key, mesh, best[1], best[2])); saved += most * (1 - best[3]); print("figure %08x part %3d, picture %d: covers %.2f of the screen, %.2f of it left with %d x %d squares%s" % (key, mesh, slot, most, best[3], best[1], best[1], ", a mask" if mask else ""))
    bits = []; rows = []
    for key, mesh, n, used in cuts:                             # one bit per square, row after row
        rows.append("{0x%08x, %d, %d, %d}" % (key, mesh, n, len(bits))); b = np.packbits(used.ravel(), bitorder="little"); bits += np.frombuffer(b.tobytes() + bytes(-len(b) % 4), "<u4").tolist()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine", "figures.h"), "w") as o:
        o.write("// Made by port/art/make_parts.py from the converted pictures: what need not be drawn of the Live2D figures.\n#pragma once\n")
        o.write("// large parts, each with the rectangle (left, bottom, right, top) in which nothing is transparent, of the part (quad) or of its picture: for each stored size of the picture\nstatic const struct { uint32_t key; int16_t mesh; int8_t size; bool quad; float box[4]; } solidParts[] = {%s};\n" % ", ".join("{0x%08x, %d, %d, %d, {%.5ff, %.5ff, %.5ff, %.5ff}}" % g for g in solid or [(0, 0, 0, 0, 0, 0, 0, 0)]))
        o.write("// flat pictures that are mostly empty: divided into n x n squares, a bit in cutBits (from `bits` on) for each square with something in it\nstatic const struct { uint32_t key; int mesh, n, bits; } cutParts[] = {%s};\nstatic const uint32_t cutBits[] = {%s};\n" % (", ".join(rows or ["{0, 0, 0, 0}"]), ", ".join("0x%x" % b for b in bits or [0])))
    print(solids, "parts can hide everything;", len(cuts), "parts are cut,", len(bits) * 4, "bytes; layers saved if all were on the screen at once: %.1f" % saved)


tables = {}
main()
