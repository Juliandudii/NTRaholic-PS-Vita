f='/home/user/ntraholic-vita-port/port/art/market.py'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
a=s.index('    def willow(self, x, y, z, h, w, seed=1):'); b=s.index('    def pine_tree(self')
s=s[:a]+'''    def willow(self, x, y, z, h, w, seed=1):
        """A weeping willow: domes of leaves, one before the other, from which the twigs hang down in strands."""
        if not self.seen(x, y, h * 3, w * 2, w): return
        rs = np.random.RandomState(seed); k = self.k; X, Y = self.at(x, y, z); H, W = h * 2.36 * k, w * 1.93 * k; th = 13 * k; self.change(self.ring((x, y, z), w * .24), "s1"); lean = W * .06
        self.fill2([(X - th, Y + 2), (X + th, Y + 2), (X + lean + th * .7, Y - H * .70), (X + lean - th * .7, Y - H * .70)], "bark"); self.fill2([(X + th * .1, Y + 2), (X + th, Y + 2), (X + lean + th * .7, Y - H * .70), (X + lean, Y - H * .70)], "bark_d"); self.line2((X - th, Y), (X + lean - th * .7, Y - H * .70), "pen"); self.line2((X + th, Y), (X + lean + th * .7, Y - H * .70), "pen"); X += lean
        # the domes: across, their top, half their width, how far their strands hang (parts of the crown's width and height); the ones at the back first
        domes = [(-.36, .80, .17, .56), (.37, .78, .16, .54), (0, 1.0, .25, .40), (-.20, .93, .21, .56), (.22, .92, .21, .58), (-.33, .72, .16, .50), (.02, .83, .22, .54), (.34, .70, .15, .48), (-.15, .70, .18, .46), (.17, .67, .17, .44)]
        for i, (cx, top, half, hang) in enumerate(domes):
            shades = ("willow_d", "willow_c", "willow_c", "willow_b") if i < 5 else ("willow_c", "willow_b", "willow_b", "willow_a"); c, R, t = X + cx * W, half * W, Y - top * H; n = max(5, int(R / (3.4 * k))); arch = R * .62; rim = []
            for j in range(-n, n + 1):                                                    # the strands, each a thin leaf shape that starts on the dome
                u = j / n; y0 = t + arch * (1 - np.sqrt(max(0, 1 - u * u * .97))); low = t + H * hang * (.72 + .28 * abs(np.sin(j * 2.1 + seed + i))) * (1 - .22 * abs(u)); b = R / n * rs.uniform(.75, 1.15); px = c + u * R; s = u * R * .10; rim.append((px, y0)); q = shades[0] if u > .55 or (j % 5 == 0) else shades[2] if j % 3 else shades[3]
                self.fill2([(px - b, y0 + b), (px, y0), (px + b, y0 + b), (px + b + s, y0 + (low - y0) * .6), (px + b * .25 + s, low), (px - b * .25 + s, low), (px - b + s, y0 + (low - y0) * .6)], q)
            for j in range(-n, n, 2):                                                     # light on the upper left of the dome
                u = (j + .5) / n
                if u < .30: y0 = t + arch * (1 - np.sqrt(max(0, 1 - u * u * .97))) + 2 * k; px = c + u * R; b = R / n * .55; self.fill2([(px - b, y0 + b), (px, y0), (px + b, y0 + b), (px + b * .3, y0 + H * hang * rs.uniform(.16, .34)), (px - b * .3, y0 + H * hang * .14)], shades[3] if j % 4 else "willow_a")
            [self.line2(p, q, "willow_p") for p, q in zip(rim, rim[1:])]

'''+s[b:]
# joints as wide and dark as the market's own
r('''                if p > y0: self.lines([(a, p, 0), (b, p, 0)], "brick_j")
                y += 59.5
            self.lines([(a, y0, 0), (a, y1, 0)], "brick_j")''','''                if p > y0: self.on_z(0, a, b, p - .8, p + .8, "brick_j")
                y += 59.5
            self.on_z(0, a - .8, a + .8, y0, y1, "brick_j")''')
# the bow: deck and hull share their edge
r('p.face([(x + L, y + 8, w + 34), (x + L + 62, m - 16, w + 58), (x + L + 62, m + 16, w + 58), (x + L, y + B - 8, w + 34)], "wood_l", "pen"); p.face([(x, y + 8, w + 34), (x - 46, m - 20, w + 52), (x - 46, m + 20, w + 52), (x, y + B - 8, w + 34)], "wood_l", "pen")','p.face([(x + L, y, w + 34), (x + L + 62, m - 16, w + 58), (x + L + 62, m + 16, w + 58), (x + L, y + B, w + 34)], "wood_l", "pen"); p.face([(x, y, w + 34), (x - 46, m - 20, w + 52), (x - 46, m + 20, w + 52), (x, y + B, w + 34)], "wood_l", "pen")')
r('for x, h in zip(rs.uniform(x0, x1, n), rs.uniform(.2, 1, n)): self.on_y(y, x, x + rs.uniform(6, 22), z0, z0 + (z1 - z0) * h, tone)','for x, h in zip(rs.uniform(x0, x1, n), rs.uniform(.1, 1, n) ** 2): a = rs.uniform(5, 12); self.face([(x, y, z0), (x + a * 2, y, z0), (x + a * 1.5, y, z0 + (z1 - z0) * h), (x + a * .6, y, z0 + (z1 - z0) * h)], tone)')
r('p.on_y(WIDE, x0, x1, w, w + 16, "moss"); p.sown_wall(WIDE, x0, x1, w + 14, w + 30, "moss", 420, 101)','p.on_y(WIDE, x0, x1, w, w + 9, "moss"); p.sown_wall(WIDE, x0, x1, w + 8, w + 26, "moss", 520, 101)')
# walls of old houses: planks at the foot, a cooler with its pipe, a meter, a vent
r('''        self.on_x(x1, y1 - 12, y1 - 4, 0, h - 6, "gutter_d", "pen"); self.gable(x0, x1, y0, y1, h, up, roof, wall, kind)''','''        if not base:                                                                      # dark boards at the foot of the walls
            self.on_y(y1, x0, x1, 0, 62, "board", "pen"); self.on_x(x1, y0, y1, 0, 62, "board_d", "pen"); [self.lines([(a, y1, 0), (a, y1, 62)], "board_j") for a in np.arange(x0 + 24, x1 - 6, 24)]; [self.lines([(x1, a, 0), (x1, a, 62)], "base_dj") for a in np.arange(y0 + 24, y1 - 6, 24)]
        a = y0 + (y1 - y0) * .5; q = rs.randint(4)
        if q == 0: self.box(x1, x1 + 26, a - 34, a + 34, h * .40, h * .40 + 46, "white", "white_l", "white_d"); self.on_x(x1 + 26, a - 10, a + 28, h * .40 + 6, h * .40 + 40, "white_g", "pen"); self.lines([(x1, a - 24, h * .40), (x1, a - 24, 66)], "trim_l")
        if q == 1: self.box(x1, x1 + 9, a - 14, a + 12, 96, 128, "trim", "trim", "trim_d"); self.on_x(x1 + 9, a - 7, a + 5, 108, 121, "glass_dl", "pen"); self.lines([(x1, a, 128), (x1, a, h - 8)], "gutter_d")
        if front and q != 1: a = x0 + (x1 - x0) * rs.uniform(.12, .2); self.on_y(y1, a - 12, a + 12, h * .56 + 24, h * .56 + 44, "trim_d", "pen"); [self.lines([(a - 11, y1, h * .56 + z), (a + 11, y1, h * .56 + z)], "band_d") for z in (29, 34, 39)]
        self.on_x(x1, y1 - 12, y1 - 4, 0, h - 6, "gutter_d", "pen"); self.gable(x0, x1, y0, y1, h, up, roof, wall, kind)''')
open(f,'w').write(s)
