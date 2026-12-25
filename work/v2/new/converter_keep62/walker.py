"""Two more views of the player's figure, for walking with the left stick.

The game only has him from behind in his flat and on the street, and only from the front in the hot spring hotel. The missing
views are worked out here from the player's own copy of the game: the front view from the large story picture, brought to the
flat tones and thin lines of the small figures, and the back view of the robe from its front view. Pictures are rows x columns x
4, first row at the top, colours not multiplied.
"""
import numpy as np
from PIL import Image, ImageFilter

HAIR, SKIN, SHIRT, SHORTS, FOOT = range(5)
TONES = {HAIR: [(0, "B17A36"), (.30, "F0AC58")], SKIN: [(0, "9E7858"), (.05, "B08969"), (.60, "F3CAA9")], SHIRT: [(0, "DBD7D1"), (.40, "FFFFFF")],
         SHORTS: [(0, "15172D"), (.40, "393B51")], FOOT: [(0, "9E7858"), (.12, "B08969"), (.42, "F3CAA9")]}
INK = {HAIR: "5A3A14", SKIN: "5E4030", SHIRT: "6E6A70", SHORTS: "090A11", FOOT: "5E4030"}
LINES = {HAIR: 48, SKIN: 44, SHIRT: 52, SHORTS: 15, FOOT: 50}  # how much darker than around it a painted line must be to stay


def rgb(s):
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)


def shrink(p, w, h, how=Image.Resampling.BOX):
    return np.asarray(Image.fromarray(p.astype(np.float32)).resize((w, h), how))


def body(px):
    ys, xs = np.where(px[:, :, 3] > 127)
    return px[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def around(m):
    p = np.pad(m, 1)
    return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def outline(px):
    """Puts a black line of one pixel around the figure."""
    out = np.zeros((px.shape[0] + 2, px.shape[1] + 2, 4), np.uint8); out[1:-1, 1:-1] = px; m = out[:, :, 3] > 0
    out[around(m) & ~m] = (0, 0, 0, 255)
    return out


def front(px, height):
    """The figure in shirt and shorts from the front, `height` pixels tall."""
    px = body(px).astype(np.float32); a = px[:, :, 3] / 255; h, w = a.shape; r, g, b = (px[:, :, i] for i in range(3))
    lum = .3 * r + .59 * g + .11 * b; y = np.arange(h)[:, None] / h * np.ones((1, w)); top, low = px[:, :, :3].max(2), px[:, :, :3].min(2); sat = (top - low) / np.maximum(top, 1)
    of = np.full((h, w), SKIN)                                 # what each spot is made of
    of[(b > r * 1.05) & (y > .3) & (y < .7) | (y > .40) & (y < .68) & (lum < 95)] = SHORTS
    of[(sat < .11) & (y < .5) & (lum > 95)] = SHIRT
    of[(y < .20) & (b < g * .80) | (y < .12) & (lum < 105) & (of == SKIN)] = HAIR
    of[(y > .84) & (sat < .16) | (y > .915)] = FOOT
    hh = height - 2; ww = round(w * hh / h); full = shrink(a, ww, hh) > .5
    lab = np.stack([shrink((of == i) * a, ww, hh) for i in range(5)]).argmax(0); q = np.zeros((hh, ww, 3), np.uint8)
    for i, tones in TONES.items():
        m, me = (of == i) & (a > .5), full & (lab == i)
        if not me.any():
            continue
        light = shrink(np.where(m, lum, 0), ww, hh) / np.maximum(shrink(m, ww, hh), 1e-3); lo, hi = np.percentile(light[me], [2, 98])
        for k, c in tones:
            q[me & ((light - lo) / max(hi - lo, 1) >= (k or -9))] = rgb(c)
    for _ in range(3):                                         # single pixels join what is around them
        code = q[:, :, 0].astype(int) << 16 | q[:, :, 1].astype(int) << 8 | q[:, :, 2]; code[~full] = -1; new = code.copy()
        for v in range(1, hh - 1):
            for u in range(1, ww - 1):
                near = code[v - 1:v + 2, u - 1:u + 2].ravel()
                if code[v, u] >= 0 and (near == code[v, u]).sum() <= 3:
                    c, n = np.unique(near[near >= 0], return_counts=True); new[v, u] = c[n.argmax()]
        q[full] = np.stack([new >> 16 & 255, new >> 8 & 255, new & 255], 2).astype(np.uint8)[full]
    dark = np.asarray(Image.fromarray(np.where(a > .6, lum, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))).astype(np.float32)
    soft = np.asarray(Image.fromarray(np.where(a > .6, lum, 200).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3 * h / hh))).astype(np.float32)
    line = shrink(np.clip(soft - dark, 0, 255), ww, hh); ink = np.zeros((hh, ww), bool)
    for i, v in LINES.items():
        ink |= (lab == i) & (line > v)
    edge = np.zeros((hh, ww), bool)                            # a line where two materials meet
    edge[:, :-1] |= (lab[:, :-1] != lab[:, 1:]) & full[:, :-1] & full[:, 1:]; edge[:-1] |= (lab[:-1] != lab[1:]) & full[:-1] & full[1:]
    ink |= edge & (np.arange(hh)[:, None] < .8 * hh)
    ink &= sum(np.roll(np.roll(ink, v, 0), u, 1).astype(int) for v in (-1, 0, 1) for u in (-1, 0, 1)) >= 2
    for i, c in INK.items():
        q[ink & full & (lab == i)] = rgb(c)
    return outline(np.dstack([q, full * np.uint8(255)]))


def turned(robe, back):
    """The figure in the robe from behind: head of the back view, no neckline and no hand at the belt."""
    robe = body(robe).copy(); h, w = robe.shape[:2]; y, x = np.mgrid[0:h, 0:w]; r, g, b = (robe[:, :, i].astype(int) for i in range(3)); full = robe[:, :, 3] > 127
    cloth, shade, belt, knot, line = rgb("4A5674"), rgb("404664"), rgb("8E7458"), rgb("6E5840"), rgb("2A2E46"); skin = full & (r > b + 25) & (r > 120)
    robe[(y < .158 * h) & ~((y > .147 * h) & (abs(x - .5 * w) > .24 * w))] = 0  # the head goes, the shoulders stay
    chest = (y >= .15 * h) & (y < .365 * h) & (x > .295 * w - .12 * (y - .15 * h)) & (x < .74 * w) & (robe[:, :, 3] > 0); robe[chest, :3] = cloth
    robe[chest & (abs(x - .50 * w) < 1) & (y > .19 * h), :3] = line                                                        # the seam down the back
    hand = skin & (x > .66 * w) & (y > .34 * h) & (y < .5 * h) & ~((y > .365 * h) & (y < .395 * h) & (x < .735 * w)); robe[hand, :3] = shade
    tie = (abs(y - .381 * h) < .021 * h) & (abs(x - .50 * w) < .05 * w); robe[tie, :3] = belt; robe[around(tie) & ~tie, :3] = 0
    robe[tie & (abs(x - .50 * w) < 1), :3] = knot
    # the head of the back view, brought to this figure's size
    back = body(back); k = 1.30; head = back[:round(.181 * back.shape[0])]; hh, hw = round(head.shape[0] * k), round(head.shape[1] * k)
    head = np.asarray(Image.fromarray(head).resize((hw, hh), Image.Resampling.NEAREST)).copy(); c = head.astype(int)
    white = (c[:, :, :3].min(2) > 200); v, u = np.mgrid[0:hh, 0:hw]; head[white | (v > .80 * hh) & (abs(u - .52 * hw) > .15 * hw)] = 0
    at = round(.50 * w - .53 * hw); rows = round(.168 * h) - hh; pad = max(0, -rows) + 2
    out = np.zeros((h + pad, w, 4), np.uint8); out[pad:] = robe; part = out[rows + pad:rows + pad + hh, at:at + hw]; m = head[:, :, 3] > 127; part[m] = head[m]
    y, x = np.mgrid[0:h + pad, 0:w]; collar = (abs(y - pad - .166 * h - .0009 * (x - .5 * w) ** 2 * 1.2) < .008 * h) & (abs(x - .50 * w) < .16 * w)
    out[collar] = (*rgb("404664"), 255); out[around(collar) & ~collar & (y - pad > .15 * h)] = (0, 0, 0, 255)
    m = out[:, :, 3] > 0; out[around(m) & ~m & (y < .2 * h)] = (0, 0, 0, 255)
    return out
