"""Paints the dry brush strokes of the port's menus. All of it is calculated, nothing comes from the game.

strokes() gives name -> coverage (0 to 1, rows x columns), in pixels of the console's screen. make_pack.py stores them in port.pack."""
import numpy as np


def _smooth(n, step, r, lo=-1, hi=1):
    k = int(n / step) + 3; v = r.uniform(lo, hi, k); x = np.arange(n) / step; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
    return v[i] * (1 - f) + v[i + 1] * f


def stroke(length, height, seed, ss=4, dry=.55, taper=10, start=18, wob=3.0, broad=1.0):
    """One stroke from left to right that runs dry: every bristle carries its own amount of paint. broad: thickness of the bristles."""
    r = np.random.default_rng(seed); l, h = length * ss, height * ss; out = np.zeros((h, l), np.float32); x = np.arange(l) / l
    top = (taper * .35 + wob + _smooth(l, l / 5, r) * wob + _smooth(l, l / 23, r) * wob * .35) * ss
    bottom = h - (taper * .35 + wob + _smooth(l, l / 4, r) * wob + _smooth(l, l / 19, r) * wob * .35) * ss
    paint = _smooth(h, 5 * ss * broad, r, -.22, .22) + _smooth(h, 1.4 * ss * broad, r, -.26, .26)
    x0 = (start * .45 + _smooth(h, h / 3.2, r) * start * .35 + _smooth(h, 2.2 * ss * broad, r) * start * .14) * ss
    x1 = l - (start * .8 + _smooth(h, h / 2.6, r) * start * .8 + _smooth(h, 1.6 * ss * broad, r) * start * .55 / broad ** .5) * ss
    for y in range(h):
        n = _smooth(l, 46 * ss, r) * .16 + _smooth(l, 13 * ss, r) * .10
        a = 1.0 + paint[y] + n - dry * np.clip((x - .42) / .58, 0, 1) ** 1.7
        c = np.clip((a - .50) * 9, 0, 1)
        e = np.clip(np.minimum(np.arange(l) - x0[y], x1[y] - np.arange(l)) / (1.5 * ss), 0, 1)
        out[y] = c * e * np.clip(np.minimum(y - top, bottom - y) / ss + .5, 0, 1)
    return out.reshape(height, ss, length, ss).mean((1, 3))


def edge(width=256, height=540):
    """The right end of the ink panel: four broad strokes on top of each other. Its left part is solid."""
    out = np.zeros((height, width), np.float32); y = -8
    for i, (h, l) in enumerate(((152, 244), (142, 196), (162, 232), (152, 184))):
        m = stroke(l, h, 31 + i, dry=.50, start=26, broad=3.4, taper=6, wob=2.2); a, b = max(0, y), min(height, y + h); part = m[a - y:b - y]
        out[a:b, :l] = np.maximum(out[a:b, :l], part); y += h - 14
    solid = np.clip((156 - np.arange(width)) / 106, 0, 1); solid = solid * solid * (3 - 2 * solid)   # slowly: the gaps between the bristles must not all begin on one line
    return np.maximum(out, solid)


def top(width, height, seed):
    """The upper edge of a wide ink field: one long stroke that is solid from its middle down."""
    m = stroke(width + 80, height * 2, seed, dry=.30, start=30, broad=3.0, taper=6, wob=2.4)[:, 40:40 + width]
    rows = np.arange(height * 2)[:, None]; m = np.maximum(m, np.clip((rows - height * .36) / (height * .22), 0, 1))
    return m[:height]


def strokes():
    return {
        "brush_edge": edge(),                                  # the ink panel of the title and the pause page
        "brush_mark": stroke(300, 58, 3),                      # behind a chosen entry
        "brush_wide": stroke(420, 74, 9),                      # behind a heading or an important button
        "brush_top": top(964, 44, 23),                          # upper edge of the stories' text box
        "brush_bar": stroke(660, 80, 17, dry=.42, start=22, broad=2.6),   # behind the display at the top of the screen
        "brush_line": stroke(420, 14, 21, start=9, wob=1, taper=2),   # under a page's title
        "brush_dab": stroke(120, 40, 5, start=12)}             # behind a number or a short word


if __name__ == "__main__":
    import sys
    from PIL import Image
    for name, m in strokes().items():
        Image.fromarray((m * 255 + .5).astype(np.uint8)).save(f"{sys.argv[1]}/{name}.png"); print(name, m.shape[::-1])
