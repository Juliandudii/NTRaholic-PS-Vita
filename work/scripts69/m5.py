import re
f='/home/user/ntraholic-vita-port/port/art/market.py'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r('n = max(5, int(R / (3.4 * k)));','n = max(5, int(R / (6.2 * k)));')
r('a = y0 + (y1 - y0) * .5; q = rs.randint(4)\n','a = y0 + 60; q = rs.randint(4)\n')
r('for z in (h * .16 + (base or 0) * .3, h * .64):','for z in (max(76, h * .16 + (base or 0) * .3), h * .64):')
r('("pine_a", "pine_b", "pine_c", "pine_d"), "pine_p", seed, leaf=9.0, specks=.02)','("pine_a", "pine_b", "pine_c", "pine_d"), "pine_p", seed, leaf=9.0, specks=.02, stem=.085)')
r('"leaf_p", seed, leaf=9.0, specks=.02)','"leaf_p", seed, leaf=9.0, specks=.02, stem=.075)')
r('''    # a closed shop, an alley, a tavern with its lantern, a house with a shutter
''','''    p.on_z(0, -36, 0, 479, WIDE, "kerb"); [p.lines([(-36, y, 0), (0, y, 0)], "kerb_j") for y in range(500, 1290, 40)]; p.on_z(0, -39, -36, 479, WIDE, "kerb_d"); p.on_z(0, -36, 0, 631, 638, "kerb_d")   # a row of light stones where the market begins
    # a closed shop, an alley, a tavern with its lantern, a house with a shutter
''')
open(f,'w').write(s)
g='/home/user/ntraholic-vita-port/port/art/yard.py'; s=open(g).read()
r('trunk="bark", crown=None, leaf=12.0, specks=.03):\n','trunk="bark", crown=None, leaf=12.0, specks=.03, stem=.045):\n'); r('th = max(5, wide * .045);','th = max(5, wide * stem);'); open(g,'w').write(s)
