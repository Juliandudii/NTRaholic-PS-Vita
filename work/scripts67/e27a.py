import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
f='art/goods.py'
sub(f,'SMALL = dict(home=house,','''def ring(s, x, y, r, w): return s.oval(x, y, r, r) & ~s.oval(x, y, r - w, r - w)
def info(s): m = s.oval(22, 22, 20, 20); s.part(m, BLUE[1], (s.lit(m, 4, 4), BLUE[2])); s.fill(s.rect(19, 19, 6, 14) | s.oval(22, 12, 3.4, 3.4), WHITE[0])
def warn(s): m = s.poly([(22, 2), (43, 41), (1, 41)]); s.part(m, GOLD[1], (s.lit(m, 4, 0), GOLD[2])); s.fill(s.rect(19.5, 15, 5.4, 13) | s.rect(19.5, 31, 5.4, 5), PEN)
def bubble(s): m = s.blob([(4, 6), (40, 6), (42, 20), (38, 31), (22, 32), (10, 42, 1), (11, 31), (3, 26)]); s.part(m, WHITE[0], (s.lit(m, 4, 4), WHITE[2])); [s.fill(s.rect(x, 17, 5, 5), PINK[2]) for x in (11, 20, 29)]
def speaker(s): m = s.poly([(3, 15), (12, 15), (24, 4), (24, 40), (12, 29), (3, 29)]); s.part(m, WHITE[0], (s.rect(3, 23, 21, 18), WHITE[2])); g = s.rect(28, 0, 16, 44) & s.poly([(18, 22), (44, 2), (44, 42)]); s.part(ring(s, 18, 22, 16, 5) & g, WHITE[0]); s.part(ring(s, 18, 22, 25, 5) & g, WHITE[0])
def trash(s): m = s.poly([(8, 13), (36, 13), (33, 42), (11, 42)]); s.part(m, STEEL[0], (s.lit(m, 5, 0), STEEL[1])); [s.fill(s.rect(x, 18, 3, 19), STEEL[3]) for x in (15.5, 21, 26.5)]; s.part(s.rect(16, 2, 12, 6), STEEL[1]); s.part(s.rect(4, 7, 36, 6), STEEL[0], (s.rect(28, 7, 12, 6), STEEL[1]))
def plus(s): s.part(s.rect(16, 3, 12, 38) | s.rect(3, 16, 38, 12), WHITE[0])
def again(s): r = ring(s, 23, 24, 17, 7) & ~s.poly([(23, 24), (0, 4), (0, 30)]); s.part(r | s.poly([(3, 24), (3, 3), (21, 17)]), WHITE[0])
def bag_(s): h = ring(s, 22, 14, 10, 4) & s.rect(0, 0, 44, 15); s.part(h, WHITE[2]); m = s.poly([(6, 14), (38, 14), (41, 42), (3, 42)]); s.part(m, PINK[0], (s.lit(m, 5, 0), PINK[1])); s.fill(s.rect(12, 19, 4, 4) | s.rect(28, 19, 4, 4), PINK[2])
def scene_(s): m = s.rect(3, 5, 38, 34); s.part(m, WHITE[1]); i = s.rect(7, 9, 30, 26); s.fill(i, SKY[1]); s.fill(i & s.poly([(5, 36), (17, 19), (26, 30), (32, 23), (42, 36)]), LEAF[1]); s.fill(s.oval(30, 15, 3.6, 3.6), GOLD[0])
def upright(d):
    P = dict(up=[(22, 4), (41, 24), (30, 24), (30, 41), (14, 41), (14, 24), (3, 24)], down=[(22, 40), (41, 20), (30, 20), (30, 3), (14, 3), (14, 20), (3, 20)], right=[(40, 22), (20, 3), (20, 14), (3, 14), (3, 30), (20, 30), (20, 41)], left=[(4, 22), (24, 3), (24, 14), (41, 14), (41, 30), (24, 30), (24, 41)])[d]
    return lambda s: s.part(s.poly(P), WHITE[0])
def fast(s): [s.part(s.poly([(x, 6), (x + 19, 22), (x, 38)]), WHITE[0]) for x in (22, 4)]
def speed(s): m = s.oval(22, 25, 20, 20) & s.rect(0, 0, 44, 36); s.part(m, WHITE[0], (s.rect(0, 31, 44, 6), WHITE[2])); [s.fill(s.oval(22 + 14 * np.cos(a), 25 - 14 * np.sin(a), 2, 2), PEN) for a in (.1, .8, 1.57, 2.34, 3.04)]; s.fill(s.poly([(20, 27), (31, 13), (25, 29)]) | s.oval(22, 27, 3, 3), RED[1])
def watch(s): s.part(s.rect(18, 0, 8, 6), STEEL[2]); s.part(s.poly([(33, 5), (39, 11), (35, 15), (29, 9)]), STEEL[2]); m = s.oval(22, 25, 18, 18); s.part(m, STEEL[0], (s.lit(m, 4, 4), STEEL[2])); s.fill(s.oval(22, 25, 13.5, 13.5), WHITE[0]); s.fill(s.poly([(20.5, 26), (20.5, 15), (23.5, 15), (23.5, 24), (30, 24), (30, 27), (22, 27)]), PEN)
def news_(s): m = s.poly([(4, 6), (34, 6), (34, 14), (41, 14), (41, 38), (4, 38)]); s.part(m, WHITE[0], (s.rect(34, 14, 8, 25), WHITE[2])); s.fill(s.rect(9, 11, 20, 6), PEN); s.fill(s.rect(9, 21, 9, 11), BLUE[0]); [s.fill(s.rect(21, y, 9, 3), DARK[1]) for y in (21, 26, 31)]


# the firms on the exchange
def can_drink(s):
    m = s.poly([(13, 8), (31, 8), (34, 12), (34, 38), (31, 42), (13, 42), (10, 38), (10, 12)]); s.part(m, RED[1], (s.rect(27, 8, 8, 35), RED[2]), (s.rect(12, 11, 4, 28), RED[0])); s.part(s.poly([(13, 4), (31, 4), (34, 10), (10, 10)]), STEEL[0], (s.rect(26, 3, 9, 8), STEEL[1])); s.part(s.rect(12, 39, 20, 3), STEEL[1])
    s.fill(s.poly([(14, 17), (17, 23), (27, 23), (30, 17), (31, 24), (27, 28), (25, 34), (19, 34), (17, 28), (13, 24)]), GOLD[0]); s.fill(s.rect(18, 27, 2.6, 2.6) | s.rect(24, 27, 2.6, 2.6), PEN)
def shop_bag(s):
    for x in (14, 24): s.part(ring(s, x + 3, 13, 8, 3) & s.rect(0, 0, 44, 14), BLUE[2])
    m = s.poly([(6, 13), (38, 13), (40, 42), (4, 42)]); s.part(m, WHITE[0], (s.rect(33, 12, 9, 31), WHITE[2])); s.fill(s.poly([(22, 36), (13, 27), (13, 22), (17, 20), (22, 24), (27, 20), (31, 22), (31, 27)]), RED[1]); s.fill(m & s.rect(0, 13, 44, 4), LEAF[1])
def dream(s): moon(s, False, 20, 22, 18); m = s.oval(32, 31, 10, 10); s.part(m, GOLD[1], (s.lit(m, 3, 3), GOLD[2])); s.fill(s.poly([(32, 25), (36, 31), (32, 37), (28, 31)]), GOLD[0])
def spring(s):
    m = s.oval(22, 33, 20, 9); s.part(m, STEEL[2], (s.lit(m, 4, 3), STEEL[3])); s.part(s.oval(22, 31, 15, 5.5), SKY[1], (s.oval(19, 30, 8, 2), WHITE[0]))
    for x, top in ((11, 8), (22, 2), (33, 8)): s.part(s.blob([(x + 1, 25, 1), (x - 4, 19), (x + 2, top + 9), (x - 2, top, 1), (x + 5, top + 8), (x, 19), (x + 4, 25, 1)]), WHITE[0])


# what flies through the picture, and the drawings on the phone's tiles
def turning(w):
    def f(s): m = s.oval(22, 22, w, 20); s.part(m, GOLD[1], (s.lit(m, max(1, w * .22), 5), GOLD[2]), (s.lit(m, -max(1, w * .12), -2), GOLD[0])); (s.fill(s.poly([(22, 10), (22 + w * .42, 22), (22, 34), (22 - w * .42, 22)]), GOLD[0]) if w > 8 else None)
    return f
def night_(s): moon(s, False, 21, 23, 18); [s.fill(star5(x, y, r), GOLD[0]) if False else s.part(s.poly([(x, y - r), (x + r * .35, y - r * .35), (x + r, y), (x + r * .35, y + r * .35), (x, y + r), (x - r * .35, y + r * .35), (x - r, y), (x - r * .35, y - r * .35)]), WHITE[0]) for x, y, r in ((36, 9, 7), (39, 27, 4.5))]
APPS = dict(hints=(bulb, 1.16), stocks=(chart, 1.2), weather=(weather("breeze"), 1.3), tasks=(clipboard, 1.16), bank=(piggy, 1.26), gear=(helmet, 1.2), arcade=(game_pad, 1.28), capsule=(capsule, 1.16), lucky=(ticket, 1.3), trophy=(cup, 1.16), music=(record, 1.2), photo=(camera, 1.24), names=(tag, 1.24), night=(night_, 1.2), pause=(lambda s: [s.part(s.rect(x, 4, 12, 36), WHITE[0], (s.rect(x + 8, 4, 5, 37), WHITE[2])) for x in (7, 25)], 1), log=(book, 1.2))


SMALL = dict(info=info, warn=warn, chat=bubble, sound=speaker, trash=trash, plus=plus, again=again, bag=bag_, picture=scene_, up=upright("up"), down=upright("down"), right=upright("right"), left=upright("left"), fast=fast, speed=speed, watch=watch, news=news_, disk=disk, bulb=bulb, spark=twinkle, bell=bell, home=house,''')
sub(f,'FLYING = dict(heart=(heart, .42),','FLYING = dict(coin0=(turning(20), .5), coin1=(turning(13), .5), coin2=(turning(5), .5), heart=(heart, .42), heart1=(lambda s: heart(s, [rgb("f2c4d4"), PINK[0], PINK[1]]), .42),')
sub(f,'JOBS = {"it_seal": lambda: one(seal, 1.35), **{"ic_" + n: (lambda f=f: one(f, .5)) for n, f in SMALL.items()}, **{f"ic_{n}_b": (lambda f=f: one(f, .8)) for n, f in HEARTS.items()},','JOBS = {"it_seal": lambda: one(seal, 1.35), **{f"ic_{n}{e}": (lambda f=f, k=k: one(f, k)) for n, f in SMALL.items() for e, k in (("", .5), ("_l", .68))}, "ic_bell_t": lambda: one(bell, .4), **{f"ic_{n}_{e}": (lambda f=f, k=k: one(f, k)) for n, f in HEARTS.items() for e, k in (("b", .8), ("c", 1))}, **{f"st_{n}{e}": (lambda f=f, k=k: one(f, k)) for n, f in dict(bull=can_drink, eday=shop_bag, fox=fox, dream=dream, spring=spring, ramen=ramen).items() for e, k in (("", .9), ("_b", 1.1))}, **{"mo_" + n: (lambda f=f, k=k: one(f, k)) for n, (f, k) in APPS.items()}, "ic_star_x": lambda: one(star, 1.3), "ic_star0_x": lambda: one(lambda s: star(s, ASH), 1.3), "ic_lock_x": lambda: one(lock, 1.27),')
