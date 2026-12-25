import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/goods.py'
sub(f,'''def one(f, k=1.0):''','''# ---- small ones: signs in the windows, and what flies about
ASH = [rgb("a5a5b2"), rgb("77778a"), rgb("55556a")]


def drop(s): m = s.blob([(22, 2, 1), (32, 18), (35, 29), (29, 40), (22, 42), (15, 40), (9, 29), (12, 18)]); s.part(m, BLUE[0], (s.lit(m, 7, 5), BLUE[1])); s.fill(s.oval(17, 28, 3, 6, 15), WHITE[0])
def bolt(s, c=GOLD): m = s.poly([(27, 1), (7, 25), (20, 25), (13, 43), (38, 17), (24, 17), (33, 1)]); s.part(m, c[0], (s.lit(m, 5, 4), c[1]))
def tick(s, c=LEAF): m = s.poly([(3, 23), (10, 16), (18, 24), (34, 6), (41, 13), (18, 38)]); s.part(m, c[0], (s.lit(m, 3, 4), c[1]))
def lock(s): h = s.oval(22, 17, 11, 13) & ~s.oval(22, 17, 5.500, 7.500) & s.rect(0, 0, 44, 22); s.part(h, STEEL[1], (s.lit(h, 3, 0), STEEL[2])); m = s.rect(7, 20, 30, 21); s.part(m, GOLD[1], (s.lit(m, 4, 4), GOLD[2])); s.fill(s.oval(22, 28, 3.500, 3.500) | s.rect(20, 28, 4, 8), GOLD[3])
def arrow(s, c=WHITE): m = s.poly([(4, 22), (24, 3), (24, 14), (41, 14), (41, 30), (24, 30), (24, 41)]); s.part(m, c[0], (s.lit(m, 3, 4), c[2]))
def twinkle(s, c=GOLD[0]): m = s.poly([(22, 1), (27, 17), (43, 22), (27, 27), (22, 43), (17, 27), (1, 22), (17, 17)]); s.part(m, WHITE[0], pen=c)
def one_leaf(s): blade(s, (6, 38), (38, 6), 11, LEAF)
def puff(s): m = s.blob([(22, 5), (34, 9), (40, 20), (36, 34), (22, 39), (8, 34), (4, 20), (10, 9)]); s.part(m, WHITE[1], (s.lit(m, 7, 7), WHITE[2]))
def petal(turned): return lambda s: s.part(s.blob([(4, 24, 1), (14, 12), (32, 10), (41, 20), (30, 32), (14, 33)] if turned else [(5, 25, 1), (16, 18), (34, 17), (41, 22), (32, 28), (16, 29)]), rgb("f2c4d4"), (s.rect(0, 24 if turned else 23, 44, 20), rgb("dca3b8")), pen=rgb("b8677d"))


SMALL = dict(star=star, star0=lambda s: star(s, ASH), heart=heart, heart0=lambda s: heart(s, [ASH[1]] * 3), drop=drop, drop0=lambda s: (s.part(s.blob([(22, 2, 1), (32, 18), (35, 29), (29, 40), (22, 42), (15, 40), (9, 29), (12, 18)]), ORANGE[0])), bolt=bolt, tick=tick, lock=lock, arrow=arrow, coin=coin, leaf=one_leaf, note=note, clock=alarm, gift=capsule, cup=cup, medal0=lambda s: cup(s, BRONZE), medal1=lambda s: cup(s, SILVER))
FLYING = dict(heart=(heart, .42), star=(star, .42), spark=(twinkle, .36), leaf=(one_leaf, .36), petal0=(petal(0), .36), petal1=(petal(1), .36), note=(note, .45), puff=(puff, .4), drop=(drop, .3))


def one(f, k=1.0):''')
sub(f,'''JOBS = {**{f"tr_{n}{e}"''','''JOBS = {**{"ic_" + n: (lambda f=f: one(f, .5)) for n, f in SMALL.items()}, **{"fx_" + n: (lambda f=f, k=k: one(f, k)) for n, (f, k) in FLYING.items()}, **{f"tr_{n}{e}"''')
f='art/outdoors.py'
sub(f,'''s = Sheet(112, 84, BLACK); body = s.blob([(34, 40)''','''s = Sheet(112, 104, BLACK); flat = s.blob; s.blob = lambda p: flat([(q[0], q[1] + 4 + .36 * (q[0] - 46) * min(1, max(0, (q[1] - 24) / 46)), *q[2:]) for q in p]); body = s.blob([(34, 40)''')
sub(f,'''    s = Sheet(104, 66, BLACK); body = s.blob([(14, 40)''','''    s = Sheet(104, 86, BLACK); lean = lambda p: [(q[0], q[1] + 6 + .32 * (q[0] - 30), *q[2:]) for q in p]; flat, thin, pen = s.blob, s.tube, s.ink; s.blob = lambda p: flat(lean(p)); s.tube = lambda p, *a: thin(lean(p), *a); s.ink = lambda p, *a, **k: pen(lean(p), *a, **k); body = s.blob([(14, 40)''')
sub(f,'s.paste(h, 1, 10)','s.paste(h, 1, 14)')
