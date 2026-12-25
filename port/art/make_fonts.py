#!/usr/bin/env python3
"""Makes the fonts of the port's own menus: python make_fonts.py <folder with the npm packages> <fonts folder> <icons.h>

Needed packages, unpacked side by side: @fontsource/protest-revolution, @fontsource/zen-maru-gothic (both SIL OFL 1.1) and
@phosphor-icons/core (MIT). The fonts get names of their own, as the OFL asks for changed versions. PortIcons.ttf holds the
icons of the menus and the console's buttons; one em is exactly the square an icon stands in."""
import math, os, re, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

# name in the code: file of the icon set (fill style; a leading * takes the bold style)
ICONS = """play:play plus:*plus load:folder-open save:floppy-disk film:film-slate gear:gear-six exit:sign-out info:info trash:trash lock:lock-simple
clock:clock calendar:calendar-dots morning:sun-horizon noon:sun evening:cloud-sun night:moon-stars battery0:battery-empty battery1:battery-low battery2:battery-medium
battery3:battery-high battery4:battery-full charging:battery-charging sound:speaker-high mute:speaker-x screen:monitor pad:game-controller text:text-aa
left:*caret-left right:*caret-right up:*caret-up down:*caret-down close:*x check:*check back:*arrow-left tap:hand-tap swipe:hand-swipe-right camera:camera image:image
chat:chat-circle-dots phone:phone bag:shopping-bag-open eye:eye eye_off:eye-slash tip:lightbulb list:list-bullets pause:pause fast:fast-forward skip:skip-forward
home:house pin:map-pin door:door-open walk:person-simple-walk energy:lightning coins:coins heart:heart heart_half:heart-half star:star trophy:trophy music:music-notes
log:scroll again:*arrow-counter-clockwise zoom_in:magnifying-glass-plus zoom_out:magnifying-glass-minus warning:warning hourglass:hourglass-medium gauge:gauge
tilt:device-rotate focus:crosshair bed:bed book:books tv:television-simple user:user users:users question:question bell:bell backpack:backpack medal:medal
smile:smiley flame:fire sparkle:sparkle chart:chart-bar prev:skip-back stop:stop record:record map:map-trifold moon:moon devil:mask-sad bath:bathtub crown:crown
bottle:beer-bottle umbrella:umbrella plug:plug sliders:sliders-horizontal palette:palette note:note-pencil timer:timer drop:drop-simple download:download-simple hand:hand""".split()

def rename(src, dst, family, style):
    f = TTFont(src); f.flavor = None
    for n in f['name'].names:
        new = {1: family, 2: style, 3: family + ' ' + style, 4: family + ' ' + style, 6: (family + '-' + style).replace(' ', ''), 16: family, 17: style}.get(n.nameID)
        if new: n.string = new
    f['name'].names = [n for n in f['name'].names if n.nameID < 19 and n.nameID not in (9, 11, 12, 18)]
    for t in ('GSUB', 'DSIG', 'gasp', 'fpgm', 'prep', 'cvt ', 'vhea', 'vmtx', 'VORG'): # the last three: for vertical writing, they would not know the heart
        if t in f: del f[t]
    f.save(dst); print(dst, len(f.getGlyphOrder()), 'glyphs')

class Shape:
    """a glyph built from simple outlines; solid parts turn one way, holes the other"""
    def __init__(self): self.pen = TTGlyphPen(None)
    def outline(self, pts, hole=False):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        if (area > 0) != hole: pts = pts[::-1]
        self.pen.moveTo(pts[0]); [self.pen.lineTo(p) for p in pts[1:]]; self.pen.closePath(); return self
    def disc(self, x, y, r, hole=False, n=72): return self.outline([(x + r * math.cos(i * 2 * math.pi / n), y + r * math.sin(i * 2 * math.pi / n)) for i in range(n)], hole)
    def bar(self, x0, y0, x1, y1, w, hole=False):
        l = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); r = w / 2
        return self.outline([(x1 + r * math.cos(a - math.pi / 2 + i * math.pi / 14), y1 + r * math.sin(a - math.pi / 2 + i * math.pi / 14)) for i in range(15)] + [(x0 + r * math.cos(a + math.pi / 2 + i * math.pi / 14), y0 + r * math.sin(a + math.pi / 2 + i * math.pi / 14)) for i in range(15)], hole)
    def box(self, x0, y0, x1, y1, r, hole=False):
        p = []
        for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)): p += [(cx + r * math.cos(math.radians(a + i * 7.5)), cy + r * math.sin(math.radians(a + i * 7.5))) for i in range(13)]
        return self.outline(p, hole)
    def glyph(self): return self.pen.glyph()

def letters(shape, font, text, x, y, size, hole=True):
    """cuts words out of a shape, in the middle of (x, y)"""
    gs, cm, em = font.getGlyphSet(), font.getBestCmap(), font['head'].unitsPerEm; k = size / em; adv = sum(gs[cm[ord(c)]].width for c in text) * k; cap = font['OS/2'].sCapHeight * k; px = x - adv / 2
    for c in text:
        g = gs[cm[ord(c)]]; g.draw(TransformPen(Rev(shape.pen) if hole else shape.pen, (k, 0, 0, k, px, y - cap / 2))); px += g.width * k

class Rev:
    """turns the outlines of a letter round, so that they become holes"""
    def __init__(self, pen):
        from fontTools.pens.reverseContourPen import ReverseContourPen
        self.p = ReverseContourPen(pen)
    def __getattr__(self, n): return getattr(self.p, n)

def buttons(bold):
    S, out = Shape, {}
    M, R = 512, 440
    def key(f): s = S(); s.disc(M, M, R); f(s); return s.glyph()
    # the crossing point of the X must not become solid again: one outline with twelve corners
    def cross(s):
        w, l = 62, 235; c = math.cos(math.pi / 4); q = [(w, w), (l, w), (l, -w), (w, -w), (w, -l), (-w, -l), (-w, -w), (-l, -w), (-l, w), (-w, w), (-w, l), (w, l)]
        s.outline([(M + (a - b) * c, M + (a + b) * c) for a, b in q], True)
    out['b_cross'] = key(cross)
    out['b_circle'] = key(lambda s: s.disc(M, M, 215, True).disc(M, M, 112))
    def tri(s, k=1):
        def t(r): return [(M + r * math.cos(math.radians(90 + 120 * i)), M - 45 + r * math.sin(math.radians(90 + 120 * i))) for i in range(3)]
        s.outline(t(275), True); s.outline(t(70))
    out['b_triangle'] = key(tri)
    out['b_square'] = key(lambda s: s.box(M - 195, M - 195, M + 195, M + 195, 20, True).box(M - 92, M - 92, M + 92, M + 92, 6))
    for n, right in (('b_l', 0), ('b_r', 1)):
        s = S(); p = [(60, 240), (60, 470), (110, 640), (230, 744), (400, 784), (964, 784), (964, 240)]; s.outline([(1024 - x, y) for x, y in p] if right else p); letters(s, bold, 'R' if right else 'L', M, M, 520); out[n] = s.glyph()
    arm, half = 440, 150
    def plus(s): return s.outline([(M - half, M - arm), (M + half, M - arm), (M + half, M - half), (M + arm, M - half), (M + arm, M + half), (M + half, M + half), (M + half, M + arm), (M - half, M + arm), (M - half, M + half), (M - arm, M + half), (M - arm, M - half), (M - half, M - half)])
    def arrow(s, a):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); s.outline([(M + c * u - d * v, M + d * u + c * v) for u, v in ((375, 0), (225, 105), (225, -105))], True)
    for n, l in (('b_pad', (0, 90, 180, 270)), ('b_pad_x', (0, 180)), ('b_pad_y', (90, 270))):
        s = plus(S()); [arrow(s, a) for a in l]; out[n] = s.glyph()
    for n, t in (('b_ls', 'L'), ('b_rs', 'R')):
        s = S(); s.disc(M, M, R).disc(M, M, R - 62, True).disc(M, M, R - 130); letters(s, bold, t, M, M, 430); out[n] = s.glyph()
    for n, t in (('b_start', 'START'), ('b_select', 'SELECT')):
        s = S(); s.box(10, 300, 1014, 724, 212); letters(s, bold, t, M, M, 262 if t == 'START' else 226); out[n] = s.glyph()
    s = S(); s.box(140, 40, 884, 984, 90).box(200, 100, 824, 924, 50, True); [s.disc(300 + 212 * i, 260 + 126 * j, 26) for i in range(3) for j in range(5)]; out['b_rear'] = s.glyph()
    return out

def icon(pkg, name):
    style = 'bold' if name[0] == '*' else 'fill'; name = name.lstrip('*'); svg = open(f'{pkg}/assets/{style}/{name}-{style}.svg').read(); pen = TTGlyphPen(None); q = TransformPen(Cu2QuPen(pen, 1.0, reverse_direction=False), (4, 0, 0, -4, 0, 1024))
    for d in re.findall(r'<path d="([^"]+)"', svg): parse_path(d, q)
    return pen.glyph()

def add_heart(path, svg):
    """the texts of the game are full of hearts and the menu fonts have none: as tall as a capital letter, standing on the line"""
    f = TTFont(path); em, cap = f['head'].unitsPerEm, f['OS/2'].sCapHeight; d = ' '.join(re.findall(r'<path d="([^"]+)"', open(svg).read())); box = BoundsPen(None); parse_path(d, box); x0, y0, x1, y1 = box.bounds
    k = cap * 1.06 / (y1 - y0); side = em * .05; pen = TTGlyphPen(None); parse_path(d, TransformPen(Cu2QuPen(pen, em / 1000, reverse_direction=False), (k, 0, 0, -k, side - x0 * k, y1 * k - cap * .03))); g = pen.glyph()
    f.setGlyphOrder(f.getGlyphOrder() + ['heart']); f['glyf']['heart'] = g; g.recalcBounds(f['glyf']); f['hmtx']['heart'] = (round((x1 - x0) * k + 2 * side), g.xMin); f['maxp'].numGlyphs = len(f.getGlyphOrder())
    for t in f['cmap'].tables:
        if t.isUnicode(): t.cmap[0x2665] = 'heart'
    f.save(path)

def main():
    src, dst, header = sys.argv[1:4]
    def f(p, w): return f'{src}/{p}/files/{p}-latin-{w}-normal.woff2'
    rename(f('protest-revolution', 400), dst + '/PortBrush.ttf', 'Port Brush', 'Regular')
    rename(f('zen-maru-gothic', 500), dst + '/PortUI-Medium.ttf', 'Port UI', 'Medium')
    rename(f('zen-maru-gothic', 900), dst + '/PortUI-Bold.ttf', 'Port UI', 'Bold')
    for w in ('Medium', 'Bold'): add_heart(f'{dst}/PortUI-{w}.ttf', src + '/phos/package/assets/fill/heart-fill.svg')
    glyphs = {n: icon(src + '/phos/package', p) for n, p in (i.split(':') for i in ICONS)}; glyphs.update(buttons(TTFont(f('zen-maru-gothic', 900))))
    order = ['.notdef'] + list(glyphs); fb = FontBuilder(1024, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap({0xf000 + i: n for i, n in enumerate(glyphs)}); glyphs['.notdef'] = TTGlyphPen(None).glyph()
    fb.setupGlyf(glyphs); table = fb.font['glyf']; fb.setupHorizontalMetrics({n: (1024, table[n].xMin if table[n].numberOfContours else 0) for n in order});  # the margin on the left has to be the outline's own, or every icon moves to the left edge of its square
    fb.setupHorizontalHeader(ascent=1024, descent=0); fb.setupNameTable({'familyName': 'Port Icons', 'styleName': 'Regular'}); fb.setupOS2(sTypoAscender=1024, usWinAscent=1024, usWinDescent=0); fb.setupPost(); fb.save(dst + '/PortIcons.ttf')
    names = [n for n in order[1:]]
    with open(header, 'w') as h: h.write('// Made by port/art/make_fonts.py: the characters of PortIcons.ttf\n#pragma once\nenum Icon : char32_t { I_NONE = 0, ' + ', '.join(f'I_{n.upper()} = 0x{0xf000 + i:x}' for i, n in enumerate(names)) + ' };\n')
    print(len(names), 'icons')
main()
