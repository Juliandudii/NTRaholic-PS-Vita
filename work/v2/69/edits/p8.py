F='/home/user/ntraholic-vita-port/port/art/inn.py'
s=open(F).read()
def sub(o,n,c=1):
    global s
    assert s.count(o)==c,(s.count(o),o[:90]); s=s.replace(o,n)
# shade and light of standing things fall on the ground only, not on the fences and walls in front of it
sub('''class Inn(Quarter):
''','''class Inn(Quarter):
    GROUNDS = ("gravel", "terrace", "moss", "walk", "wood_soil", "grass", "soil", "pave", "road"); ground = False

    def change(self, pts, to, flat=False):
        if not self.ground and to not in ("_s", "s1"): super().change(pts, to, flat); return
        r = self.mask(pts if flat else [self.at(*q) for q in pts])
        if r is None: return
        old = self.px[r[0]].copy(); super().change(pts, to, flat); u, back = np.unique(old, return_inverse=True); keep = np.array([not self.t.kind[n][0].startswith(self.GROUNDS) for n in u])[back].reshape(old.shape); new = self.px[r[0]]; new[keep] = old[keep]

    def glow(self, *a, **b):
        self.ground = True
        try: super().glow(*a, **b)
        finally: self.ground = False

''')
# steam: flat veils above the water, no wisps
a=s.index('    def steam(self, x, y, z, h, w, seed):'); b=s.index('    def ', a+10) if s.find('    def ', a+10)>0 and s.find('    def ', a+10)<s.index('# ---- the parts') else s.index('# ---- the parts')
s=s[:a]+'''    def steam(self, x, y, z, w, seed):
        """Steam above hot water: flat veils that lie on it, paler in the middle."""
        rs = np.random.RandomState(seed); X, Y = self.at(x, y, z); r = w * 1.93 * self.k * .5; oval = lambda cx, cy, a, b: [(cx + np.cos(t) * a, cy + np.sin(t) * b) for t in np.linspace(0, 2 * np.pi, 40, endpoint=False)]
        for q, n, kind in ((1.0, 4, "v1"), (.62, 3, "v2")):
            for i in range(n): self.change(oval(X + ((i - (n - 1) / 2) * .46 + rs.uniform(-.06, .06)) * r * q, Y - (14 + (i % 2) * 9) * self.k - r * .06, r * q * rs.uniform(.36, .5), r * q * rs.uniform(.10, .16)), kind, True)


'''+s[b:]
sub('p.steam(x, y, 6, 150, 120, s)','p.steam(x, y, 6, 250, s)')
sub('((x0 + 330, y0 + 250, 1), (x0 + 430, y0 + 330, 2), (x0 + 330, m + 230, 3), (x0 + 440, m + 300, 4))','((x0 + 330, y0 + 210, 1), (x0 + 430, y0 + 330, 2), (x0 + 330, m + 210, 3), (x0 + 430, m + 320, 4))')
# the small roof around the main house: two sides that meet at the corner
a=s.index('    def skirt(self, side, at, a0, a1, z, out=70'); b=s.index('    def torii(self')
s=s[:a]+'''    def skirts(self, x0, x1, y0, y1, z, out=78, drop=38):
        """The small roof between two storeys; its two sides meet at the corner."""
        a, b, c, d = (x0 - 30, y1 + out, z - drop), (x1 + out, y1 + out, z - drop), (x1 + out, y0 - 30, z - drop), 7; self.tiled((c, b), ((x1, y0 - 30, z), (x1, y1, z)), 3, "tile_d", "tile_m", 40); self.tiled((a, b), ((x0 - 30, y1, z), (x1, y1, z)), 3, "tile", "tile_n", 40)
        self.line2(self.at(x1, y1, z), self.at(*b), "tile_c"); self.face([a, b, (b[0], b[1], b[2] - d), (a[0], a[1], a[2] - d)], "beam_l", "pen"); self.face([c, b, (b[0], b[1], b[2] - d), (c[0], c[1], c[2] - d)], "beam", "pen")

'''+s[b:]
sub('p.skirt("x", x1, y0 - 30, y1 + 66, f + 6, 82, 40); p.skirt("y", y1, x0 - 30, x1 + 66, f + 6, 72, 36)','p.skirts(x0, x1, y0, y1, f + 6)')
sub('''    p.glow((x1 + 150, c, 0), (210, 150, 90), "w")


def wing''','''

def wing''')
sub('''    # the light of the veranda and of the door on the ground
''','''    # the light of the veranda and of the door on the ground
    p.glow((620, -783, 0), (210, 150, 90), "w")
''')
sub('(640, -660, 66, 110, 81), (640, -920, 66, 110, 82)','(560, -600, 66, 110, 81), (560, -970, 66, 110, 82)')
# the edge of the terrace: a course of flat stones; in front of the baths only moss, nothing that stands
a=s.index('def around(p):'); b=s.index('def bank(p):')
s=s[:a]+'''def around(p):
    """The edge of the terrace: a course of flat stones on top of the wall."""
    rs = np.random.RandomState(83); w = 30
    for side, at, a0, a1 in (("x", EDGE_X, -2600, EDGE_Y), ("y", EDGE_Y, -3000, EDGE_X - w)):
        a = a0
        while a < a1:
            b = min(a1, a + rs.uniform(64, 118)); q = (at - w, at, a, b) if side == "x" else (a, b, at - w, at); p.on_z(0, *q, rs.choice(["wall_s", "wall_s_l", "wall_s"]), "wall_s_j"); a = b
    p.lines([(EDGE_X - w, -2600, 0), (EDGE_X - w, EDGE_Y - w, 0), (-3000, EDGE_Y - w, 0)], "pen"); p.lines([(EDGE_X, -2600, 0), (EDGE_X, EDGE_Y, 0), (-3000, EDGE_Y, 0)], "pen")


'''+s[b:]
sub('garden(p); bath(p); around(p); bridge(p, 330, 500)','around(p); garden(p); bath(p); bridge(p, 330, 500)')
s=s.replace('p.bamboo("x", 1236, q, min(q + 162, a1), 96)','p.bamboo("x", 1218, q, min(q + 162, a1), 96)'); sub('things.append((1236 + a + 60,','things.append((1218 + a + 60,')
sub('p.masonry("x", 5200, 0, 1, z - 1, z, 1) if False else None\n','\n')
sub('f = np.zeros((self.h, self.w), bool)[m[0]] if False else None; ','')
open(F,'w').write(s)
