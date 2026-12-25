f='/home/user/ntraholic-vita-port/port/art/market.py'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
# the reflections: from where the lanterns and lamps really hang
a=s.index('    # the lanterns of the five stands: every light hangs'); b=s.index('    boat(p, 560, 1560, dash, rs)')
s=s[:a]+'''    # the lanterns of the five stands: every light hangs upside down below the water's surface, drawn out and broken by the waves
    def mirrored(X, Y, y):
        """Where the image of something lies that the game shows at this point and that hangs y centimetres down the street's side."""
        x = X / 1.93 + y; z = ((x + y) * .965 - Y) / 2.36; return p.at(x, y, 2 * w - z)
    for X0, Y0 in ((-1932, 735), (-1428, 1015), (-944, 1283), (60, 1779), (548, 2019)):
        for i in range(15):
            r, c = divmod(i, 5); a, b = mirrored(X0 + 72 * c - (4 if r else 0), Y0 + 36 * c + (0, 118, 222)[r], 1188); hot = (i * 2 + r) % 3; n = 9
            for j in range(-n, n + 1):
                f = 1 - abs(j) / (n + 1); q = rs.uniform(-1, 1); dash(a + q * (3 + 9 * (1 - f)) * k, b + j * 6.4 * k, (26 * f + 4) * rs.uniform(.62, 1.1), ("mir_a" if f > .62 and hot else "mir_b") if f > .3 else "mir_c", 2.3)
    # the blue lamps of the street
    for X, Y in ((-1550, 558), (-801, 932), (-78, 1332), (681, 1706)):
        for dx, dy in ((-40, 40), (40, -40)):
            a, b = mirrored(X + dx, Y + dy, 962)
            for j in range(-7, 8): dash(a + rs.uniform(-5, 5) * k, b + j * 7 * k, rs.uniform(5, 13) * (1 - abs(j) / 10), "mir_k" if abs(j) < 3 else "mir_n", 2)
'''+s[b:]
s=s.replace('\n\nSTAND = 1165                                                      # how far down the street\'s side the lantern stands are\n','\n')
r('    boat(p, 560, 1560, dash, rs)','    boat(p, 470, 1352, dash, rs)')
r('p.wire((x - 40, m, w + 52), (x - 120, WIDE, LOW - 14), 14, "gold_d")','p.wire((x - 40, m, w + 52), (x - 96, WIDE, w + 84), 10, "gold_d"); p.face(p.ring((x - 96, WIDE, w + 82), 7, "y"), "iron_d", "pen"); p.wire((x + L + 60, m, w + 56), (x + L + 110, WIDE, w + 84), 10, "gold_d"); p.face(p.ring((x + L + 110, WIDE, w + 82), 7, "y"), "iron_d", "pen")')
# traffic keeps to the left: the van waits in the lane further away, the stop lines lie on the side the cars come from
r('for x0, x1, y in ((2076, 2266, 560), (2268, 2452, 1004))','for x0, x1, y in ((2270, 2452, 566), (2076, 2264, 1000))')
r('p.van_low(2066, 196, z, 300, 128)','p.van_low(2300, 236, z, 300, 128)')
r('H, W = h * 2.36 * k, w * 1.93 * k; th = 9 * k;','H, W = h * 2.36 * k, w * 1.93 * k; th = 13 * k;')
open(f,'w').write(s)
