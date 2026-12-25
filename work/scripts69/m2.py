f='/home/user/ntraholic-vita-port/port/art/market.py'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
# light: weaker, closer to the colour of the ground
r('"c1": (1.10, (2, 6, 10), 1), "c2": (1.24, (4, 12, 19), 1), "c3": (1.42, (8, 22, 31), 1)','"c1": (1.05, (0, 2, 4), 1), "c2": (1.11, (1, 5, 8), 1), "c3": (1.20, (3, 9, 13), 1)')
r('"w1": (1.10, (9, 7, 0), .12), "w2": (1.24, (22, 17, 1), .12), "w3": (1.42, (40, 31, 5), .12)','"w1": (1.06, (6, 5, 0), .12), "w2": (1.15, (15, 12, 1), .12), "w3": (1.28, (30, 24, 4), .12)')
r('"l1": (1.08, (12, 6, 0), .8), "l2": (1.20, (28, 15, 0), .8), "p1": (1.05, (13, 2, 13), 1), "p2": (1.14, (27, 5, 26), 1)','"l1": (1.05, (8, 4, 0), .8), "l2": (1.13, (19, 10, 0), .8), "p1": (1.02, (7, 1, 7), 1), "p2": (1.05, (14, 2, 14), 1)')
r('r=(230, 150, 84)','r=(190, 120, 62)')
# the houses behind: a little further away
r('    p.haze = .62\n','    p.haze = .68\n'); r('    p.haze = .48\n','    p.haze = .56\n'); r('    p.haze = .34\n','    p.haze = .42\n'); r('    p.haze = .26\n','    p.haze = .30\n')
# the gate's light falls as a slanted field, the way the light of the market's windows does
r('p.glow((1975, 782, z), (215, 132), "p", squash=1.15)','p.change([(LONG, 610, z), (2060, 640, z), (2060, 950, z), (LONG, 975, z)], "p1"); p.change([(LONG, 655, z), (1990, 676, z), (1990, 912, z), (LONG, 930, z)], "p2")')
r('    p.lamp(2526, 590, 300, z, -1); p.lamp(2020, 1190, 128 + 40, z, 1) if False else None\n','    p.lamp(2526, 590, 300, z, -1)\n')
r('p.van_low(2330, 90, z, 300, 128); p.bicycle_low(2004, 180, z, "red"); p.bicycle_low(2004, 306, z, "blue_l")','p.bicycle_low(2006, 1000, z, "red"); p.bicycle_low(2010, 1130, z, "blue_l"); p.van_low(2066, 196, z, 300, 128)')
r('p.willow(520, y + 120, z, 330, 300, 113); p.lamp(760, y + 90, 280, z); p.bench(900, y + 180, z); p.willow(1130, y + 110, z, 300, 280, 114); p.lamp(1390, y + 90, 280, z)','p.willow(500, y + 130, z, 330, 300, 113); p.lamp(735, y + 96, 280, z); p.bench(850, y + 180, z); p.lamp(1130, y + 96, 280, z); p.willow(1330, y + 120, z, 300, 280, 114)')
r('self.change(self.ring((x, y, z), w * .34), "s2"); lean = W * .10','self.change(self.ring((x, y, z), w * .24), "s1"); lean = W * .10')
r('("stone", "4a4e5b"), ("stone_l", "545866"), ("stone_d", "3a3d4a"), ("stone_j", "30323e"), ("moss", "3a463f")','("stone", "40434f"), ("stone_l", "4d515e"), ("stone_d", "32343f"), ("stone_j", "2b2d38"), ("moss", "34403b")')
open(f,'w').write(s)
