import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/sprite.py'
sub(f,'''    def __init__(self, w, h, pen=PEN):
        self.w, self.h, self.pen = w, h, pen; self.px = np.zeros((h, w, 4), np.uint8); self.last = np.zeros((h, w), bool)
        self.Y, self.X = np.mgrid[0:h, 0:w] + .5
''','''    def __init__(self, w, h, pen=PEN, k=1):
        """k: a larger drawing of the same thing: its shapes grow, the pen stays one pixel wide."""
        w, h = int(round(w * k)), int(round(h * k)); self.w, self.h, self.pen, self.k = w, h, pen, k; self.px = np.zeros((h, w, 4), np.uint8); self.last = np.zeros((h, w), bool)
        self.Y, self.X = (np.mgrid[0:h, 0:w] + .5) / k
''')
sub(f,'''        way = []
        for x, y in np.floor(p).astype(int):''','''        way = []
        for x, y in np.floor(p * self.k).astype(int):''')
sub(f,'''        m = np.zeros((self.h, self.w), bool); p = np.asarray([q[:2] for q in points], float); q = np.roll(p, -1, 0)''','''        m = np.zeros((self.h, self.w), bool); p = np.asarray([q[:2] for q in points], float); q = np.roll(p, -1, 0)  # points in units, k pixels each''')
sub(f,'''    def rect(self, x, y, w, h):''','''    def moved(self, m, dx, dy):
        return shifted(m, int(round(dx * self.k)), int(round(dy * self.k)))

    def lit(self, m, dx=2, dy=2):
        """The part of an area that lies away from the light, which comes from the upper left; with negative numbers the part towards it."""
        return m & ~self.moved(m, -dx, -dy)

    def rect(self, x, y, w, h):''')
sub(f,'''q = np.zeros_like(self.px); h, w = min(o.h, self.h - y), min(o.w, self.w - x);''','''q = np.zeros_like(self.px); x, y = int(round(x * self.k)), int(round(y * self.k)); h, w = min(o.h, self.h - y), min(o.w, self.w - x);''')
