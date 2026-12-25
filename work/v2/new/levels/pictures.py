"""Picture work of the converter: enlarging, shrinking and reducing to 256 colours.

All pictures are arrays of rows x columns x 4 whose colours are already multiplied by the alpha. That way soft edges mix
without dark or light fringes, both here and on the console.
"""
import numpy as np
from PIL import Image


def premultiply(px):
    a = px[:, :, 3:4].astype(np.uint16)
    return np.dstack([((px[:, :, :3] * a + 127) // 255).astype(np.uint8), px[:, :, 3]])


def scale(px, w, h):
    """Shrinks (or enlarges a little) with a filter that keeps lines crisp and adds no ringing."""
    if (px.shape[1], px.shape[0]) == (w, h):
        return px
    out = np.dstack([np.asarray(Image.fromarray(np.ascontiguousarray(px[:, :, i])).resize((w, h), Image.Resampling.HAMMING)) for i in range(4)])
    return np.minimum(out, out[:, :, 3:4])                    # rounding must not lift a colour above its alpha


def _neighbour(r, y, x):
    return ((y, x), (-x, y), (-y, -x), (x, -y))[r]


def enlarge(px):
    """Twice the size for flat drawn art: slanted edges and thin lines become smooth instead of stepped (the published xBR rules)."""
    h, w = px.shape[:2]
    q = np.pad(px, ((2, 2), (2, 2), (0, 0)), "edge").astype(np.float32); wide = w + 4
    y = q[:, :, :3] @ np.array([.299, .587, .114], np.float32)
    f = np.stack([y, (q[:, :, 2] - y) * .4, (q[:, :, 0] - y) * .5, q[:, :, 3] * .8], 2)
    out = np.repeat(np.repeat(q[2:-2, 2:-2], 2, 0), 2, 1)
    side, below = np.abs(f[:, 1:] - f[:, :-1]).sum(2) > 1, np.abs(f[1:] - f[:-1]).sum(2) > 1
    left, right, down, up = side[2:-2, 1:1 + w], side[2:-2, 2:2 + w], below[2:2 + h, 2:-2], below[1:1 + h, 2:-2]
    f, q = f.reshape(-1, 4), q.reshape(-1, 4)
    names = dict(B=(-1, 0), C=(-1, 1), D=(0, -1), E=(0, 0), F=(0, 1), G=(1, -1), H=(1, 0), I=(1, 1), F4=(0, 2), I4=(1, 2), H5=(2, 0), I5=(2, 1))
    for r, active in enumerate((down & right, right & up, up & left, left & down)):      # one corner of the pixels after the other
        cy, cx = np.nonzero(active)
        for part in range(0, len(cy), 1 << 19):
            ry, rx = cy[part:part + (1 << 19)], cx[part:part + (1 << 19)]
            here = (ry + 2) * wide + rx + 2; n = {k: np.dot(_neighbour(r, *v), (wide, 1)) for k, v in names.items()}
            v = {k: f[here + o] for k, o in n.items()}
            d = lambda a, b: np.abs(v[a] - v[b]).sum(1)
            eh, ef, ec, eg, fb, hd, ei = d("E", "H"), d("E", "F"), d("E", "C"), d("E", "G"), d("F", "B"), d("H", "D"), d("E", "I")
            fi4, hi5 = d("F", "I4"), d("H", "I5")
            along = ec + eg + d("I", "H5") + d("I", "F4") + 4 * d("H", "F")
            across = hd + hi5 + fi4 + fb + 4 * ei
            same = 12
            rule = ((fb >= same) & (hd >= same)) | ((ei < same) & (fi4 >= same) & (hi5 >= same)) | (eg < same) | (ec < same)
            on = (along < across) & rule
            weak = (along <= across) & ~on
            ke, ki = d("F", "G"), d("H", "C")
            flat = on & (2 * ke <= ki) & (eg > 1) & (d("D", "G") > 1)
            steep = on & (ke >= 2 * ki) & (ec > 1) & (d("B", "C") > 1)
            new = np.where((ef <= eh)[:, None], q[here + n["F"]], q[here + n["H"]])
            corner = np.where(flat & steep, .875, np.where(flat | steep, .75, np.where(on, .5, np.where(weak, .25, 0)))).astype(np.float32)
            for (sy, sx), k in (((1, 1), corner), ((1, -1), np.where(flat, np.float32(.25), 0)), ((-1, 1), np.where(steep, np.float32(.25), 0))):
                oy, ox = _neighbour(r, sy, sx); m = k > 0
                ty, tx = 2 * ry[m] + (oy + 1) // 2, 2 * rx[m] + (ox + 1) // 2
                old = out[ty, tx]; out[ty, tx] = old + (new[m] - old) * k[m][:, None]
    return (out + .5).astype(np.uint8)


# ---- 256 colours
WEIGHT = np.array([.9, 1.15, .75, 1.1], np.float32)           # how much the eye notices a difference in red, green, blue and alpha
BAYER = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
                  [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]], np.float32)


def _nearest(c, pal):
    """Index of the nearest palette colour and the squared distance."""
    at, dist, p2 = np.empty(len(c), np.int32), np.empty(len(c), np.float32), (pal * pal).sum(1)
    for i in range(0, len(c), 1 << 16):
        b = c[i:i + (1 << 16)]
        d = p2 - 2 * (b @ pal.T)
        k = d.argmin(1)
        at[i:i + len(b)] = k
        dist[i:i + len(b)] = d[np.arange(len(b)), k] + (b * b).sum(1)
    return at, np.maximum(dist, 0)


def _palette(c, n, count, rounds):
    """The best `count` colours for the colours c that occur n times: split the worst group again and again, then move the middles."""
    groups = [np.arange(len(c))]
    def rate(g):
        w = n[g][:, None]; m = (c[g] * w).sum(0) / w.sum(); v = ((c[g] - m) ** 2 * w).sum(0)
        return float(v.max()), int(v.argmax()), float(m[v.argmax()])
    info = [rate(groups[0])]
    while len(groups) < count:
        k = max(range(len(groups)), key=lambda i: info[i][0])
        if info[k][0] <= 1e-3:
            break
        g, (_, axis, middle) = groups[k], info[k]
        lower = c[g, axis] <= middle
        if lower.all() or not lower.any():
            info[k] = (0, 0, 0); continue
        groups[k], info[k] = g[lower], rate(g[lower])
        groups.append(g[~lower]); info.append(rate(g[~lower]))
    pal = np.array([(c[g] * n[g][:, None]).sum(0) / n[g].sum() for g in groups], np.float32)
    for _ in range(rounds):
        k, _ = _nearest(c, pal)
        total = np.bincount(k, n, len(pal))
        mean = np.stack([np.bincount(k, n * c[:, i], len(pal)) for i in range(4)], 1) / np.maximum(total, 1e-9)[:, None]
        pal = np.where(total[:, None] > 0, mean, pal).astype(np.float32)
    return pal


def quantise(px, count=256, rounds=5):
    """(palette of count x 4 bytes, index per pixel, squared error per pixel). Smooth shades are mixed from two neighbouring colours."""
    h, w = px.shape[:2]
    flat = np.ascontiguousarray(px).view(np.uint32).reshape(-1)
    uniq, inv, n = np.unique(flat, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    col = uniq.view(np.uint8).reshape(-1, 4)
    if len(uniq) <= count:
        pal = np.zeros((count, 4), np.uint8); pal[:len(uniq)] = col
        return pal, inv.astype(np.uint8).reshape(h, w), 0.
    c = col.astype(np.float32) * WEIGHT
    if len(uniq) > 30000:                                     # similar colours together while looking for the palette
        key = (uniq >> 3 & 0x1f) | (uniq >> 10 & 0x3f) << 5 | (uniq >> 19 & 0x1f) << 11 | (uniq >> 27) << 16
        _, back = np.unique(key, return_inverse=True); back = back.reshape(-1)
        m = np.bincount(back, n); cs = np.stack([np.bincount(back, n * c[:, i]) for i in range(4)], 1) / m[:, None]
        cs, ns = cs.astype(np.float32), m.astype(np.float32)
    else:
        cs, ns = c, n.astype(np.float32)
    ns = np.sqrt(ns) * np.minimum(ns, 64) ** .5               # large plain areas should not take all colours
    clear = uniq[0] == 0
    if clear:                                                 # nothing at all keeps an exact entry of its own
        keep = (cs > 0).any(1); cs, ns = cs[keep], ns[keep]
    pal = _palette(cs, ns, count - int(clear), rounds)
    if clear:
        pal = np.vstack([np.zeros((1, 4), np.float32), pal])
    whole = np.clip(np.round(pal / WEIGHT), 0, 255); whole[:, :3] = np.minimum(whole[:, :3], whole[:, 3:4])
    pal = (whole * WEIGHT).astype(np.float32)
    first, dist = _nearest(c, pal)
    index = first[inv].astype(np.uint8)
    rough = dist > 1.5                                        # colours between two entries of the palette
    if rough.any():
        ids = np.flatnonzero(rough); second = np.empty(len(ids), np.int32); part = np.empty(len(ids), np.float32)
        near = np.argsort(((pal[:, None] - pal[None]) ** 2).sum(2), 1)[:, 1:17]
        for i in range(0, len(ids), 1 << 15):
            b = ids[i:i + (1 << 15)]; x = c[b]; a = pal[first[b]]; cand = near[first[b]]; e = pal[cand] - a[:, None]
            t = np.clip(((x - a)[:, None] * e).sum(2) / np.maximum((e * e).sum(2), 1e-6), 0, .5)
            err = (((x - a)[:, None] - e * t[:, :, None]) ** 2).sum(2) + .06 * (e * e).sum(2) * t   # a bit against strong dots
            k = err.argmin(1); r = np.arange(len(b)); second[i:i + len(b)] = cand[r, k]; part[i:i + len(b)] = t[r, k]
        pos = np.full(len(uniq), -1, np.int32); pos[ids] = np.arange(len(ids))
        p = pos[inv]; here = np.flatnonzero(p >= 0); p = p[here]
        mix = BAYER[(here // w) & 7, (here % w) & 7] / 64 + 1 / 128 < part[p]
        index[here[mix]] = second[p[mix]].astype(np.uint8)
    out = np.zeros((count, 4), np.uint8); out[:len(whole)] = whole.astype(np.uint8)
    return out, index.reshape(h, w), float((dist * n).sum() / n.sum())


# ---- how a picture is stored
RGBA8, A8, PAL8, PAL4 = 0, 4, 5, 6


def _loss(a, b):
    """Average and largest difference that is left when the console mixes neighbouring pixels."""
    a, b = a.astype(np.int32), b.astype(np.int32)
    if min(a.shape[:2]) > 1:
        a, b = ((p[:-1, :-1] + p[1:, :-1] + p[:-1, 1:] + p[1:, 1:]) / 4 for p in (a, b))
    d = np.abs(a - b)
    return float(np.sqrt((d * d).mean())), float(d.max())


def lean(px):
    """Halves width or height as long as nobody could tell: soft light and plain areas need very few pixels."""
    for axis in (0, 1):
        while px.shape[axis] >= 16:
            h, w = px.shape[:2]; size = (w, h // 2) if axis == 0 else (w // 2, h)
            small = np.dstack([np.asarray(Image.fromarray(np.ascontiguousarray(px[:, :, i])).resize(size, Image.Resampling.BOX)) for i in range(4)])
            back = np.dstack([np.asarray(Image.fromarray(small[:, :, i]).resize((w, h), Image.Resampling.BILINEAR)) for i in range(4)]).astype(np.int32)
            d = np.abs(back - px)
            if d.max() > 12 or (d * d).mean() > 2.2:
                break
            px = small
    return px


def store(px, rate, square=0):
    """Brings a picture (colours multiplied) to `rate` times its size and 256 or 16 colours: kind, width, height, data.

    square: the picture was drawn in squares of so many pixels; it is redrawn from one pixel of each, with smooth edges."""
    h, w = px.shape[:2]
    if square > 1:
        px = px[square // 2::square, square // 2::square]; more = rate * square
        while more > 1.15:
            px = enlarge(px); more /= 2
    elif rate > 1.15:
        px = enlarge(px)
    px = lean(scale(px, min(4096, max(1, round(w * rate))), min(4096, max(1, round(h * rate)))))
    h, w = px.shape[:2]
    if w * h <= 400:
        return RGBA8, w, h, np.ascontiguousarray(px).tobytes()
    if w * h >= 128 * 128:                                    # worth half the memory if it looks the same
        pal, index, _ = quantise(px, 16, 3)
        rms, most = _loss(pal[index], px)
        if rms <= .8 and most <= 7:
            if w & 1:
                index = np.hstack([index, index[:, -1:]])
            return PAL4, w, h, pal.tobytes() + (index[:, ::2] << 4 | index[:, 1::2]).tobytes()
    pal, index, _ = quantise(px)
    return PAL8, w, h, pal.tobytes() + index.tobytes()


def solid(kind, out):
    """No part of this stored picture is transparent, not even a little: what lies behind it need not be drawn."""
    b = np.frombuffer(out, np.uint8)
    if kind == RGBA8:
        return bool((b[3::4] == 255).all())
    if kind not in (PAL8, PAL4):
        return False
    n = 256 if kind == PAL8 else 16; used = np.unique(b[n * 4:]) if n == 256 else np.unique(np.concatenate([b[64:] >> 4, b[64:] & 15]))
    return bool((b[:n * 4].reshape(n, 4)[used, 3] == 255).all())


# ---- the file: "NTXP", version, number of pictures, start of the data; per picture 48 bytes; the data as LZ4 blocks
def write_pack(path, table, blocks):
    """table: (file, number, only for (128: nothing in it is transparent), w, h, x, y, cw, ch, stored w, stored h, kind, smooth, wrap, packed size, size, offset in blocks)."""
    import struct
    start = 16 + 48 * len(table)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sIII", b"NTXP", 2, len(table), start))
        for file, pid, only, w, h, x, y, cw, ch, vw, vh, kind, smooth, wrap, packed, size, at in table:
            f.write(struct.pack("<qIHHHHHHHHBBBBIIQ", pid, file, w, h, x, y, cw or w, ch or h, vw, vh, kind, smooth, wrap, only, packed, size, start + at))
        for b in blocks:
            f.write(b)
