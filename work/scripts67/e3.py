import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/outdoors.py'
P='/home/user/ntraholic-vita-port/port/'
s=open(P+f).read()
a=s.index('def head(s, x, y'); b=s.index('def cat_tail(k):')
new='''def head(s, x, y, eyes="open"):
    """The head, seen a little from its right side; x, y: its middle. eyes: open, shut, up (looking up), shy (wide, the ears laid back)."""
    q = lambda pts: [(p[0] * 1.08 + x, p[1] + y, *p[2:]) for p in pts]; shy = eyes == "shy"
    far = s.blob(q([(7, -11), (13, -16), (23, -17, 1), (20, -9), (14, -3)] if shy else [(5, -13), (9, -21), (15, -27, 1), (18, -17), (15, -6)])); s.part(far, FUR, (s.blob(q([(12, -11), (20, -15), (16, -6)] if shy else [(10, -13), (14, -23), (17, -11)])), SHADE))
    near = s.blob(q([(-12, -3), (-18, -9), (-21, -17, 1), (-11, -16), (-3, -11)] if shy else [(-14, -4), (-16, -15), (-14, -25, 1), (-7, -20), (-2, -13)])); s.part(near, FUR, (s.blob(q([(-12, -7), (-18, -14), (-8, -12)] if shy else [(-12, -8), (-13, -20), (-6, -14)])), PINKISH))
    skull = s.blob(q([(-8, -14), (0, -16), (9, -14), (15, -8), (17, 1), (15, 8), (9, 13), (1, 16), (-7, 15), (-13, 11), (-16, 4), (-15, -5)]))
    s.part(skull, FUR, (s.blob(q([(10, -16), (12, -4), (9, 6), (2, 16), (20, 20), (24, -4)])), SHADE), open=near | far)
    s.fill(s.blob(q([(-5, 2), (-12, 5), (-14, 10), (-7, 16), (2, 17), (7, 11), (4, 5)])) & skull, CREAM); s.fill(s.poly(q([(-6, -8), (-4, -8), (-2, 4), (-7, 4)])) & skull, CREAM); s.fill(s.blob(q([(-4, 14), (2, 13), (8, 9), (9, 15), (0, 19)])) & skull, GREY)
    for l in ([(-9, -14), (-8, -9)], [(-5, -16), (-5, -10)], [(0, -16), (-2, -10)], [(16, 0), (11, 0)], [(16, 5), (12, 4)]):
        s.ink(q(l), SHADE if l[0][0] < 8 else DEEP, inside=skull, smooth=False)
    c = dict(k=BLACK, g=EYE, w=WHITE[0])
    if eyes == "shut":
        s.rows(x - 14, y - 1, "k....k\\n.kkkk.", c); s.rows(x + 1, y - 1, "k.....k\\n.kkkkk.", c)
    elif shy:
        s.rows(x - 14, y - 4, ".kkkk.\\nkgggggk\\nkgkkgk\\nkgkkgk\\nkgggg.\\n.gggg.", c); s.rows(x + 1, y - 4, ".kkkkk.\\nkgggggk\\nkggkkgk\\nkggkkgk\\n.gggggk\\n..gggg.", c)
    elif eyes == "up":
        s.rows(x - 14, y - 4, ".kkkk.\\nkgkkgk\\nkgkkgk\\nkggggk\\n.gggg.", c); s.rows(x + 1, y - 4, ".kkkkk.\\nkggkkgk\\nkggkkgk\\nkgggggk\\n.gggg..", c)
    else:
        s.rows(x - 14, y - 3, ".kkkk.\\nkgkkgk\\nkgkkgk\\n.gkkg.\\n..gg..", c); s.rows(x + 1, y - 3, ".kkkkk.\\nkggkkgk\\nkggkkgk\\n.ggkkg.\\n..ggg..", c)
    s.rows(x - 8, y + 6, "nnn\\n.n.\\n.k.\\nk.kk", dict(k=BLACK, n=NOSE)); return skull


def cat_body(paw=0):
    """Sitting, without its head; paw: how far it lifts one for the feather. Its feet follow the railing, which goes down to the right."""
    s = Sheet(100, 122, BLACK); sit = lambda pts: [(p[0], p[1] + .3 * (p[0] - 36) * min(1, max(0, (p[1] - 62) / 38)), *p[2:]) for p in pts]; blob = lambda pts: s.blob(sit(pts))
    body = blob([(31, 40), (23, 52), (19, 64), (20, 78), (24, 90), (40, 98), (62, 100), (74, 95), (79, 84), (75, 70), (66, 56), (54, 44)])
    s.part(body, FUR, (blob([(58, 40), (57, 58), (64, 76), (66, 96), (50, 110), (88, 110), (92, 70), (70, 44)]), SHADE))
    for l in ([(63, 52), (57, 57), (53, 64)], [(69, 60), (62, 66), (58, 73)]):
        s.ink(sit(l), DEEP, inside=body)
    bib = blob([(24, 40), (14, 58), (14, 76), (16, 96), (33, 100), (42, 96), (44, 80), (43, 62), (44, 46)]) & body; s.fill(bib, CREAM)
    under = s.blob([(22, 42), (27, 52), (38, 55), (50, 50), (50, 40)]) & body; s.fill(under, SHADE); s.fill(under & bib, GREY)
    haunch = blob([(47, 90), (52, 78), (61, 72), (71, 74), (78, 85), (75, 97), (62, 103), (50, 102)])
    s.part(haunch, FUR, (blob([(67, 71), (72, 83), (67, 95), (52, 105), (82, 112), (88, 83)]), SHADE), open=blob([(66, 60), (110, 60), (110, 110), (70, 110), (70, 80)]) & body)
    s.ink(sit([(60, 78), (55, 83), (53, 89)]), DEEP, inside=haunch)
    s.fill(blob([(28, 78), (40, 78), (40, 101), (28, 101)]) & body, CLOTH[2])                  # between the front legs it is dark
    right = blob([(36, 70), (37, 88), (36, 100), (33, 106), (37, 111), (46, 110), (47, 101), (48, 88), (51, 74)])
    s.part(right, CREAM, (blob([(43, 66), (43, 90), (43, 116), (58, 116), (58, 66)]), GREY), open=s.rect(20, 60, 40, 22) & body)
    if paw:
        lift = {1: [(24, 66), (15, 74), (6, 80), (1, 86), (4, 92), (12, 91), (22, 86), (33, 80), (39, 70)], 2: [(22, 58), (12, 56), (3, 50), (-1, 44), (4, 39), (12, 42), (21, 47), (32, 53), (40, 62), (34, 74)]}[paw]
        lift = [(x + 2, y) for x, y in lift]; leg = s.blob(lift); s.part(leg, CREAM, (shifted(leg, 0, 5) & ~shifted(leg, 0, -4), GREY), open=s.rect(20, 46, 40, 40) & body)
        for d in (0, 3): s.ink([(lift[4][0] - 1, lift[4][1] - 5 - d), (lift[4][0] + 2, lift[4][1] - 5 - d)] if paw == 1 else [(lift[4][0] - 3 + d, lift[4][1] + 1), (lift[4][0] - 3 + d, lift[4][1] + 3)], inside=leg, smooth=False)
    else:
        left = blob([(19, 66), (21, 86), (21, 99), (17, 105), (20, 109), (31, 109), (33, 101), (35, 88), (38, 70)])
        s.part(left, CREAM, (blob([(31, 72), (29, 92), (30, 114), (42, 114), (42, 72)]), GREY), open=s.rect(20, 50, 40, 32) & body)
    foot = blob([(48, 104), (53, 99), (62, 99), (67, 104), (62, 109), (50, 110)]); s.part(foot, CREAM, (blob([(44, 107), (72, 105), (72, 120), (44, 120)]), GREY))
    for x, y in ((22, 107), (26, 107), (38, 109), (42, 109), (53, 107), (57, 107))[2 if paw else 0:]:
        p = sit([(x, y)])[0]; s.ink([p, (p[0], p[1] + 2)], smooth=False)
    return s


'''
s=s[:a]+new+s[b:]
s=s.replace('EYE = rgb("7ebf53"); NOSE = rgb("b08969")','EYE = rgb("7ebf53"); NOSE = rgb("aa5b52"); PINKISH = rgb("c4776a")')
s=s.replace('''def cat_head(eyes):
    s = Sheet(42, 50, BLACK); head(s, 20, 30, eyes); return s''','''def cat_head(eyes):
    s = Sheet(48, 50, BLACK); head(s, 23, 30, eyes); return s''')
s=s.replace('h = Sheet(60, 60, BLACK); head(h, 26, 32, "shut"); s.paste(h, 2, 10)','h = Sheet(60, 60, BLACK); head(h, 26, 32, "shut"); s.paste(h, 1, 10)')
# the bowl: a real fish on top
a=s.index('def bowl(food):'); b=s.index('# ---- the flower boxes')
s=s[:a]+'''def bowl(food):
    s = Sheet(44, 30); d = 6; rim = s.oval(22, 8 + d, 19, 6); body = s.blob([(3, 8 + d, 1), (7, 18 + d), (22, 22 + d), (37, 18 + d), (41, 8 + d, 1), (22, 14 + d)]); s.part(body, BLUE[1], (s.rect(26, 0, 30, 40), BLUE[2])); s.part(rim, BLUE[0]); inner = s.oval(22, 8 + d, 15, 4); s.part(inner, BLUE[2])
    if food == 1:
        heap = s.blob([(9, 14), (14, 9), (22, 7), (30, 9), (35, 14), (30, 17), (14, 17)]); s.part(heap, WOOD[3], (s.blob([(24, 6), (26, 12), (22, 18), (38, 18), (38, 8)]), WOOD[4]))
        for x, y in ((14, 12), (19, 10), (18, 14), (25, 11), (23, 15), (30, 13)): s.fill(s.rect(x, y, 2, 1), WOOD[2])
    if food == 2:
        fish = s.blob([(4, 9), (9, 4), (17, 2), (25, 5), (29, 8), (25, 12), (16, 14), (8, 13)]) & (s.Y < 15); tail = s.poly([(27, 8), (38, 0), (36, 8), (39, 14)]); s.part(tail, STEEL[2]); s.part(fish, STEEL[1], (s.blob([(4, 9), (12, 10), (28, 9), (24, 16), (8, 16)]), WHITE[0]), open=tail)
        s.ink([(12, 5), (14, 8), (12, 11)], STEEL[3], inside=fish); s.fill(s.rect(8, 6, 2, 2), BLACK); s.ink([(17, 4), (20, 6)], STEEL[2], inside=fish, smooth=False); s.ink([(21, 6), (24, 8)], STEEL[2], inside=fish, smooth=False)
    return s


'''+s[b:]
# livelier roses: three to a stem group, buds between them
a=s.index('def rose(ripe):'); b=s.index('def weeds(g, rnd):')
s=s[:a]+'''def rose(ripe):
    P1, P2, P3 = rgb("e08aa0"), rgb("c45a78"), rgb("8d3452")

    def bloom(g, cx, cy, small):
        m = g.blob([(cx - 6, cy - 1), (cx - 3, cy - 5), (cx + 2, cy - 5), (cx + 6, cy - 2), (cx + 4, cy + 4), (cx, cy + 5), (cx - 4, cy + 4)] if small else [(cx - 8, cy - 2), (cx - 5, cy - 7), (cx, cy - 8), (cx + 6, cy - 7), (cx + 8, cy - 1), (cx + 6, cy + 5), (cx, cy + 7), (cx - 6, cy + 5)])
        g.fill(grown(m) & ~m & (g.px[..., 3] > 0), PEN); g.fill(m, P1); low = shifted(m, 2, 3) & m; g.fill(low & ~shifted(m, -2, -3), P2)
        g.rows(cx - 4, cy - 4, "..rrr..\\n.r...r.\\n.r.r..r\\nr..rr.r\\n.r....r\\n..rrrr." if not small else ".rrr.\\nr.r.r\\nr..r.\\n.rr..", dict(r=P3)); g.fill(g.rect(cx - 5, cy - 5, 2, 1) & m, rgb("f2c0cc"))

    def f(g, rnd):
        heads = []
        for i, (x, y) in enumerate(spots(4, 13, LONG - 13)):
            t = (52 if ripe else 30) + (4, -7, 7, -3)[i]; bow = (-3, 2, -1, 4)[i]; top = (x + bow, y - t); g.ink([(x, y), (x + bow * .1, y - t * .5), top], LEAF[3]); g.ink([(x + 1, y), (x + 1 + bow * .1, y - t * .5), (top[0] + 1, top[1])], LEAF[2])
            for j, h in enumerate(np.arange(5, t - 5, 5.6)):
                side = 1 if j % 2 else -1; bx = x + bow * (h / t) ** 2
                for k in range(3 if h < t * .55 else 2): leaf(g, bx, y - h, 90 - side * (78 - 30 * k) + rnd.randint(-10, 10), 12 - 3 * h / t, 7, LEAF[(2, 1, 1)[k] if h < t * .5 else (1, 0)[k]], LEAF[3 if h < t * .5 else 2])
            heads.append((int(top[0]), int(top[1]) - 3, i)); side = (1, -1, 1, -1)[i]
            if ripe:
                bx, by = int(x + side * 9), int(y - t * .55); g.ink([(x, y - t * .3), (bx, by)], LEAF[3], smooth=False); g.fill(g.oval(bx, by - 2, 3, 4), LEAF[1]); g.fill(g.oval(bx, by - 4, 2, 3), P2); g.fill(g.rect(bx - 1, by - 7, 1, 2), P1)
        for x, y, i in heads:
            if ripe: bloom(g, x, y, i == 3)
            else: g.fill(g.oval(x + .5, y + 1, 2.8, 4), LEAF[1]); g.fill(g.oval(x + .5, y - 1, 1.6, 2.6), P1)
    return f


'''+s[b:]
# the can in three positions, signs, finds and the feather
a=s.index('def can():'); b=s.index('PLANTS = {')
s=s[:a]+'''def can(turn=0):
    """The watering can, its spout to the left; turn: how far it is tipped."""
    s = Sheet(100, 78); c, d = np.cos(np.radians(-turn)), np.sin(np.radians(-turn)); at = lambda p: (52 + (p[0] - 50) * c - (p[1] - 34) * d, 44 + (p[0] - 50) * d + (p[1] - 34) * c, *p[2:]); R = lambda pts: [at(p) for p in pts]; oval = lambda x, y, rx, ry: s.oval(*at((x, y)), rx, ry, -turn)
    way = R([(56, 14), (66, 8), (75, 18), (72, 34), (63, 42)]); handle = s.tube(way, 3, 3); s.part(handle, STEEL[2], (handle & ~shifted(handle, -2, -1), STEEL[3]))
    spout = s.poly(R([(38, 44), (38, 34), (12, 12), (7, 16)])); s.part(spout, STEEL[1], (s.poly(R([(38, 46), (38, 40), (10, 14), (5, 18)])), STEEL[2])); rose_ = s.poly(R([(2, 16), (10, 4), (14, 7), (7, 19)])); s.part(rose_, STEEL[0], (s.poly(R([(5, 18), (12, 6), (15, 8), (8, 20)])), STEEL[1]))
    body = s.blob(R([(35, 20, 1), (65, 20, 1), (68, 50, 1), (51, 55), (33, 50, 1)]), .6); s.part(body, STEEL[1], (s.poly(R([(56, 10), (57, 60), (80, 60), (80, 10)])), STEEL[2]), (s.poly(R([(39, 26), (43, 27), (42, 46), (38, 45)])), STEEL[0])); s.ink(R([(34, 42), (50, 47), (67, 42)]), STEEL[3], inside=body)
    s.part(oval(50, 20, 15, 5), STEEL[0]); s.part(oval(50, 20, 11, 3), STEEL[3]); grip = s.tube(R([(36, 18), (42, 5), (56, 4), (64, 16)]), 2, 2); s.part(grip, STEEL[2], (grip & ~shifted(grip, 0, -2), STEEL[3])); return s


SIGNS = {  # what a box needs, in a white bubble
    "drop": ("....d....\\n....d....\\n...ddd...\\n..dddde..\\n..ddddde.\\n.dwdddde.\\n.dwdddde.\\n..dddde..\\n...eee...", dict(d=BLUE[0], e=BLUE[1], w=WHITE[0])),
    "ripe": ("....g....\\n....g....\\n...ggg...\\n.gggwggg.\\ngggwwwggo\\n.oggwggo.\\n...ggo...\\n....o....\\n....o....", dict(g=GOLD[1], o=GOLD[2], w=GOLD[0])),
    "weed": (".l.....l.\\n.ll...ll.\\n..lm.lm..\\nl.lm.lm.l\\nll.mlm.ll\\n.lmmmmml.\\n..mmmmm..\\n...mmm...\\n...rrr...", dict(l=rgb("8f974a"), m=rgb("6d7a3a"), r=EARTH[0])),
    "plus": ("...ggg...\\n...gdg...\\n...gdg...\\ngggGdGggg\\ngddddddde\\ngggGdGgge\\n..egde...\\n...gde...\\n...eee...", dict(g=LEAF[0], d=LEAF[0], G=LEAF[0], e=LEAF[1])),
}


def sign(name):
    s = Sheet(25, 28); m = s.blob([(3, 2, 1), (21, 2, 1), (22, 4), (22, 17), (21, 19, 1), (16, 19, 1), (12.5, 25, 1), (9, 19, 1), (3, 19, 1), (2, 17), (2, 4)], .3); s.part(m, WHITE[0], (s.rect(0, 17, 30, 12), WHITE[2])); s.fill(s.rect(10, 18, 5, 2), WHITE[2]); s.rows(8, 6, *SIGNS[name]); return s


def coin(k=0):
    """A coin as the game draws them, turning on its edge; k: 0 to 3."""
    s = Sheet(24, 26); w = (10, 7, 2.5, 7)[k]; m = s.oval(12, 13, w, 11); s.part(m, GOLD[1], (m & ~shifted(m, -2, -2), GOLD[2])); inner = s.oval(12, 13, max(.6, w - 3), 8)
    if w > 3: s.fill(inner & ~s.oval(12, 13, w - 4, 7), GOLD[2]); s.fill(s.rect(11, 8, 2, 10), GOLD[3]); s.fill(s.oval(12, 13, w - 1, 10) & ~s.oval(12.8, 13.8, w - 1, 10), GOLD[0])
    return s


def ball():
    """A capsule from the machine."""
    s = Sheet(26, 26); m = s.oval(13, 13, 11, 11); s.part(m, WHITE[1], (s.rect(0, 13, 30, 14), PINK[1]), (s.oval(13, 13, 11, 11) & ~s.oval(11, 11, 11, 11) & s.rect(0, 13, 30, 14), PINK[2]), (s.oval(13, 13, 11, 11) & ~s.oval(11, 11, 11, 11) & s.rect(0, 0, 30, 12), WHITE[2])); s.fill(s.rect(0, 12, 30, 2) & m, PEN); s.fill(s.rect(7, 5, 4, 2) | s.rect(6, 7, 2, 2), WHITE[0]); s.fill(s.rect(8, 16, 3, 1), PINK[0]); return s


def feather(k):
    """The toy at the end of its string; k: 0 to 2, how the air bends it."""
    s = Sheet(46, 48); d = (k - 1) * 7; P = [(PINK[0], PINK[1], PINK[2]), (BLUE[0], BLUE[1], BLUE[2]), (GOLD[0], GOLD[1], GOLD[2])]
    for i, (ex, ey) in enumerate(((9 + d, 36), (37 + d, 36), (23 + d, 43))):
        a = np.array([23, 9.]); b = np.array([min(43, max(3, ex)), ey], float); u = (b - a) / np.hypot(*(b - a)); v = np.array([-u[1], u[0]]); l = np.hypot(*(b - a)); q = lambda t, w: tuple(a + u * t * l + v * w); m = s.blob([(*q(0, 0), 1), q(.3, 3.6), q(.7, 5.2), (*q(1, 0), 1), q(.7, -5.2), q(.3, -3.6)]); c = P[i]
        s.part(m, c[0], (s.poly([q(-.1, 0), q(1.1, 0), q(1.1, 12), q(-.1, 12)]), c[1])); s.ink([q(.05, 0), q(.95, 0)], c[2], inside=m, smooth=False)
        for t in (.45, .7): s.ink([q(t, 0), q(t + .14, 5)], c[2], inside=m, smooth=False)
    knot = s.oval(23, 7, 3.4, 3.4); s.part(knot, WOOD[2], (s.oval(24.500, 8.500, 2.500, 2.500), WOOD[3])); return s


'''+s[b:]
s=s.replace('''"cat_head": lambda: cat_head("open"), "cat_head_shut": lambda: cat_head("shut"),''','''**{"cat_head" + ("" if e == "open" else "_" + e): (lambda e=e: cat_head(e)) for e in ("open", "shut", "up", "shy")},''')
s=s.replace('''"can": can,''','''**{f"can{k}": (lambda k=k: can((0, 16, 34)[k])) for k in range(3)}, **{"sign_" + n: (lambda n=n: sign(n)) for n in SIGNS}, **{f"coin{k}": (lambda k=k: coin(k)) for k in range(4)}, "ball": ball, **{f"feather{k}": (lambda k=k: feather(k)) for k in range(3)},''')
open(P+f,'w').write(s)
