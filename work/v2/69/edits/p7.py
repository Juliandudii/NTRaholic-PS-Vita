F='/home/user/ntraholic-vita-port/port/art/inn.py'
s=open(F).read()
def sub(o,n,c=1):
    global s
    assert s.count(o)==c,(s.count(o),o[:90]); s=s.replace(o,n)
sub('for q in (-300, -100, 100, 300, 462): p.on_y(y1, q - 5, q + 5, f + 6, h, "beam", None)','for q in (-316, -95, 125, 345, 460): p.on_y(y1, q - 5, q + 5, f + 6, h, "beam", None)')
sub('for q in np.arange(y0, y1, 208): p.on_x(x1, q - 5, q + 5, f + 6, h, "beam_d", None)','for q in np.arange(y0 + 1, y1 + 9, 208): p.on_x(x1, q - 5, q + 5, f + 6, h, "beam_d", None)')
# behind the house: the path lies below the fence
a=s.index('    p.sown([(-420, -400), (0, 1950)], "moss_l", 420, 61'); b=s.index('    for x, y, w, h, s in ((-190, 180, 90, 46, 1)')
s=s[:a]+'''    p.sown([(-420, -400), (0, 1950)], "moss_l", 420, 61, (12, 4), only=("moss_d",)); p.on_z(0, -430, 0, 1090, 1250, "terrace"); p.slabs(-430, 0, 1094, 1246, 70, 76, "terrace", "terrace_j", 0, .5); p.bamboo("x", -262, 40, 1040, 170); p.bamboo("x", -262, 1290, END + 40, 170)
'''+s[b:]
# rounder stones, painted like those in the game's bath: a light top, a dark foot
a=s.index('    def rock(self, x, y, z, w, h, seed=1, foam=False):'); b=s.index('    def masonry(self')
s=s[:a]+'''    def rock(self, x, y, z, w, h, seed=1, foam=False):
        """A boulder: round, light where the moon falls on it, dark at its foot."""
        X, Y = self.at(x, y, z); k = self.k; W, H = w * 1.93 * k * .5, h * 2.36 * k + w * .25 * k
        if X + W < -8 or X - W > self.w + 8 or Y < -8 or Y - H > self.h: return
        rs = np.random.RandomState(seed); n = 26; a = np.linspace(0, 2 * np.pi, n, endpoint=False); wave = lambda s: 1 + s * (np.sin(2 * a + rs.uniform(0, 6)) + .8 * np.sin(3 * a + rs.uniform(0, 6)) + .5 * np.sin(5 * a + rs.uniform(0, 6))); cy = Y - H * .42; r = wave(.055)
        out = lambda q, dx, dy, r: [(X + dx * W + np.cos(t) * W * q * f, cy + dy * H + np.sin(t) * (H * .58 if np.sin(t) < 0 else H * .46) * q * f) for t, f in zip(a, r)]
        if foam: self.fill2([(X + np.cos(t) * W * 1.22, Y - H * .04 + np.sin(t) * W * .44) for t in a], "foam_d"); self.fill2([(X + np.cos(t) * W * 1.10, Y - H * .05 + np.sin(t) * W * .38) for t in a], "foam")
        p = out(1, 0, 0, r); self.fill2(p, "rock_d"); m = self.mask(p)
        if m is None: return
        for q, dx, dy, tone in ((.93, -.10, -.10, "rock"), (.62, -.20, -.22, "rock_l")):           # clipped to the stone itself
            g = self.mask(out(q, dx, dy, wave(.10)))
            if g is None: continue
            f = np.zeros((self.h, self.w), bool)[m[0]] if False else None; (ys, xs), (yt, xt) = m[0], g[0]; y0, y1, x0, x1 = max(ys.start, yt.start), min(ys.stop, yt.stop), max(xs.start, xt.start), min(xs.stop, xt.stop)
            if y1 > y0 and x1 > x0: both = m[1][y0 - ys.start:y1 - ys.start, x0 - xs.start:x1 - xs.start] & g[1][y0 - yt.start:y1 - yt.start, x0 - xt.start:x1 - xt.start]; self.px[y0:y1, x0:x1][both] = self.tone(tone)
        if W > 26 * k: u = rs.uniform(-.1, .3); self.line2((X + u * W, cy - H * .05), (X + (u + .22) * W, cy + H * .22), "rock_e"); self.line2((X + (u + .22) * W, cy + H * .22), (X + (u + .16) * W, cy + H * .34), "rock_e")
        [self.line2(q, v, "pen") for q, v in zip(p, p[1:] + p[:1])]

'''+s[b:]
# branches that hang less regularly
sub('''r = W * .5 * (1 - t) ** .82 * rs.uniform(.92, 1.07) + W * .035; m = max(4, int(5 + r / (9 * k))); left, right = [], []
            for j in range(m + 1):
                u = j / m; drop = r * .20 * np.sin(u * np.pi * .5) + rs.uniform(-.5, .5) * r * .05; q = (X + (u * 2 - 1) * r, low - r * .30 * (1 - abs(u * 2 - 1)) * 0 + (abs(u * 2 - 1)) * -r * .16 + (r * .13 if j % 2 else 0)); left.append(q)''','''r = W * .5 * (1 - t) ** .82 * rs.uniform(.90, 1.09) + W * .035; m = max(3, int(3 + r / (15 * k))); left = []; tips = np.sort(np.clip((np.arange(m) + .5) / m + rs.uniform(-.28, .28, m) / m, 0, 1)); gaps = [0.0] + list((tips[1:] + tips[:-1]) / 2) + [1.0]
            for j in range(m):                                    # its lower edge: twigs that hang down, each a little different
                for u, d in ((gaps[j], -.02), ((gaps[j] * .45 + tips[j] * .55), .07), (tips[j], rs.uniform(.12, .24)), ((gaps[j + 1] * .45 + tips[j] * .55), .06)): left.append((X + (u * 2 - 1) * r, low - abs(u * 2 - 1) * r * .20 + d * r * (1 - .35 * abs(u * 2 - 1))))
            left.append((X + r, low - r * .20))''')
# windows mirrored in the river: rows of short strokes that follow the wall's slope
sub('''    for a0, a1, b0, b1 in ((60, 190, 90, 196), (300, 470, 90, 196), (60, 200, 318, 424), (300, 440, 318, 424)):
        for u in np.arange(a0 + 16, a1, 34): mirrored(u, END, b0, b1, 26, ("mir_a", "mir_b", "mir_c") if a0 < 300 or b0 < 200 else ("mir_b", "mir_b", "mir_c"))
''','''    for a0, a1, b0, b1, warm in ((60, 190, 90, 196, 0), (300, 470, 90, 196, 1), (60, 200, 318, 424, 1), (300, 440, 318, 424, 0)):
        r = np.random.RandomState(a0 + b0); n = int((b1 - b0) * 2.36 / 8.5); m = max(2, int((a1 - a0) / 44))
        for i in range(n):
            e = 1 - abs(2 * (i + .5) / n - 1); sway = 9 * np.sin(i * 1.1 + a0)
            for j in range(m):
                if r.rand() < .24 + .2 * (e < .3): continue
                u = a0 + (a1 - a0) * (j + r.uniform(.2, .8)) / m; X, Y = p.at(u, END, 2 * w - (b0 + (b1 - b0) * (i + .5) / n)); half = (a1 - a0) / m * 1.93 * .5 * r.uniform(.45, 1.25); q = r.rand(); dash(X + (sway + r.uniform(-6, 6)) * k, Y, half, "mir_c" if e < .22 or q < .16 else "mir_b" if q < .62 - .25 * warm else "mir_a", 2.6, .10)
''')
open(F,'w').write(s)
