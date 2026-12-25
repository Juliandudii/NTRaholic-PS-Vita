"""Builds the small font files the port ships: the characters of data/glyphs.txt and of tailor/texts.tsv
taken from Liberation Sans and Noto Sans CJK (both SIL Open Font License 1.1), plus pictures of the console's buttons.

usage: python make_fonts.py <glyphs.txt> <LiberationSans dir> <NotoSansCJK-Regular.ttc> <out dir>
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
from fontTools import subset
from fontTools.ttLib import TTFont, TTCollection

def add_keys(f):
    """Pictures of the console's buttons at U+E000...: cross, circle, triangle, square, L, R, D-pad, left and right stick."""
    import math
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    gs, cmap = f.getGlyphSet(), f.getBestCmap(); cy, R, W = 660, 1030, 2220; cx = W / 2
    def circle(p, r, hole=False, x=cx, y=cy):              # 8 curves; holes run the other way round
        n, k = 8, 1 / math.cos(math.pi / 8); a = [(math.pi * 2 * i / n) * (1 if hole else -1) for i in range(n + 1)]
        p.moveTo((round(x + r * math.cos(a[0])), round(y + r * math.sin(a[0]))))
        for i in range(n): m = (a[i] + a[i + 1]) / 2; p.qCurveTo((round(x + r * k * math.cos(m)), round(y + r * k * math.sin(m))), (round(x + r * math.cos(a[i + 1])), round(y + r * math.sin(a[i + 1]))))
        p.closePath()
    def poly(p, pts, hole=False):
        area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if (area > 0) != hole: pts = pts[::-1]             # outlines clockwise, holes counter-clockwise
        p.moveTo(tuple(map(round, pts[0]))); [p.lineTo(tuple(map(round, q))) for q in pts[1:]]; p.closePath()
    def letter(p, c, x, y, s):                             # a letter as a hole
        r = DecomposingRecordingPen(gs); gs[cmap[ord(c)]].draw(r); g = f['glyf'][cmap[ord(c)]]; mx, my = (g.xMin + g.xMax) / 2, (g.yMin + g.yMax) / 2; T = lambda q: (round(x + (q[0] - mx) * s), round(y + (q[1] - my) * s)); cur = None; path = []
        for op, a in r.value:                              # turn every contour round
            if op == 'moveTo': path = [('m', a[0])]
            elif op == 'lineTo': path.append(('l', a[0]))
            elif op == 'qCurveTo': path.append(('q', a))
            elif op == 'closePath':
                pts = [path[0][1]]; segs = []
                for k, v in path[1:]: segs.append((k, pts[-1], v)); pts.append(v if k == 'l' else v[-1])
                if pts[-1] != pts[0]: segs.append(('l', pts[-1], pts[0]))
                p.moveTo(T(segs[-1][2] if segs[-1][0] == 'l' else segs[-1][2][-1]))
                for k, a0, v in reversed(segs):
                    if k == 'l': p.lineTo(T(a0))
                    else: p.qCurveTo(*[T(q) for q in reversed(v[:-1])], T(a0))
                p.closePath()
    def ring(p): circle(p, R); circle(p, R - 125, True)
    def bar(p, x0, y0, x1, y1, w): d = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2; poly(p, [(x0 + nx, y0 + ny), (x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny)])
    def cross(p): ring(p); a = 430; bar(p, cx - a, cy - a, cx + a, cy + a, 190); bar(p, cx - a, cy + a, cx + a, cy - a, 190)
    def round_(p): ring(p); circle(p, 560); circle(p, 370, True)
    def tri(p): ring(p); t = lambda r: [(cx + r * math.sin(a), cy - 40 + r * math.cos(a)) for a in (0, math.tau / 3, math.tau * 2 / 3)]; poly(p, t(740)); poly(p, t(360), True)
    def square(p): ring(p); a, b = 510, 325; poly(p, [(cx - a, cy - a), (cx - a, cy + a), (cx + a, cy + a), (cx + a, cy - a)]); poly(p, [(cx - b, cy - b), (cx - b, cy + b), (cx + b, cy + b), (cx + b, cy - b)], True)
    def shoulder(c):
        def d(p):                                          # a filled plate, its outer upper corner cut, with the letter in it
            a, b, h, k = 60, W - 60, 760, 460; pts = [(a, cy - h), (a, cy + h - k), (a + k * .3, cy + h - k * .3), (a + k, cy + h), (b, cy + h), (b, cy - h)]
            poly(p, pts if c == 'L' else [(W - x, y) for x, y in pts]); letter(p, c, cx, cy - 10, .95)
        return d
    def pad(p): a, w = R, 330; poly(p, [(cx - w, cy - a), (cx - w, cy - w), (cx - a, cy - w), (cx - a, cy + w), (cx - w, cy + w), (cx - w, cy + a), (cx + w, cy + a), (cx + w, cy + w), (cx + a, cy + w), (cx + a, cy - w), (cx + w, cy - w), (cx + w, cy - a)])
    def stick(c): return lambda p: (circle(p, R), circle(p, R - 90, True), circle(p, R - 200), letter(p, c, cx, cy, .72))
    order = f.getGlyphOrder()
    for i, d in enumerate((cross, round_, tri, square, shoulder('L'), shoulder('R'), pad, stick('L'), stick('R'))):
        p = TTGlyphPen(gs); d(p); g = p.glyph(); n = f'key{i}'; f['glyf'][n] = g; g.recalcBounds(f['glyf']); f['hmtx'][n] = (W, g.xMin); order = order + [n] if n not in order else order
        for t in f['cmap'].tables:
            if t.isUnicode(): t.cmap[0xe000 + i] = n
    f.setGlyphOrder(order); f['maxp'].numGlyphs = len(order)

def cut(job):
    src, num, chars, out, name = job
    o = subset.Options(); o.layout_features = []; o.hinting = False; o.desubroutinize = False; o.name_IDs = [0, 1, 2, 13, 14]; o.notdef_outline = True; o.recalc_bounds = False; o.drop_tables += ['vhea', 'vmtx', 'VORG', 'GPOS', 'GSUB', 'GDEF', 'BASE', 'DSIG']
    f = TTFont(src, fontNumber=num) if num >= 0 else TTFont(src)
    cm = f.getBestCmap(); have = [c for c in chars if c in cm]
    s = subset.Subsetter(o); s.populate(unicodes=have); s.subset(f)
    for r in f['name'].names:   # a changed font must not carry the reserved name
        if r.nameID == 1: r.string = name
    if 'glyf' in f: add_keys(f)
    p = os.path.join(out, name + ('.otf' if 'CFF ' in f else '.ttf')); f.save(p)
    return os.path.basename(p), have, os.path.getsize(p)

def main():
    if len(sys.argv) != 5: sys.exit(__doc__)
    glyphs, lib, noto, out = sys.argv[1:]; os.makedirs(out, exist_ok=True)
    own = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tailor', 'texts.tsv')     # the port's own words
    text = {ord(c) for c in open(glyphs, encoding='utf8').read() + open(own, encoding='utf8').read() if ord(c) >= 32}
    latin = sorted({c for c in range(32, 0x250)} | {c for c in text if c < 0x2e00} | set(range(0x2010, 0x2040)))
    han = sorted({c for c in text if c >= 0x2000 and not 0xac00 <= c < 0xd7a4 and not 0x1100 <= c < 0x1200 and not 0x3130 <= c < 0x3190} | {0x2661, 0x2665} | set(range(0x3000, 0x3100)) | set(range(0xff01, 0xffa0)))
    kor = sorted({c for c in text if 0xac00 <= c < 0xd7a4 or 0x1100 <= c < 0x1200 or 0x3130 <= c < 0x3190} | set(range(0x3131, 0x3164)))
    faces = {f['name'].getDebugName(1): i for i, f in enumerate(TTCollection(noto).fonts)}
    num = lambda r: faces['Noto Sans CJK ' + r]
    jobs = [(os.path.join(lib, 'LiberationSans-Regular.ttf'), -1, latin, out, 'PortSans-Regular'), (os.path.join(lib, 'LiberationSans-Bold.ttf'), -1, latin, out, 'PortSans-Bold'),
            (noto, num('JP'), han, out, 'PortCJK-JP'), (noto, num('SC'), han, out, 'PortCJK-SC'), (noto, num('TC'), han, out, 'PortCJK-TC'), (noto, num('KR'), kor, out, 'PortCJK-KR')]
    left = {c for c in text if c != 0x7f}
    with ProcessPoolExecutor(3) as ex:
        for name, have, size in ex.map(cut, jobs):
            print(f'{name}: {len(have)} characters, {size // 1024} KB'); left -= set(have)
    print('characters no font has:', ' '.join(f'U+{c:04X}' for c in sorted(left)) or 'none')

if __name__ == '__main__': main()
