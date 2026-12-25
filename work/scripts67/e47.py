import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
f='art/sprite.py'
sub(f,'''    def __init__(self, w, h, pen=PEN, k=1):
        """k: a larger drawing of the same thing: its shapes grow, the pen stays one pixel wide."""
        w, h = int(round(w * k)), int(round(h * k)); self.w,''','''    def __init__(self, w, h, pen=PEN, k=1, room=0):
        """k: a larger drawing of the same thing: its shapes grow, the pen stays one pixel wide. room: so many pixels more on each side."""
        w, h = int(round(w * k)) + 2 * room, int(round(h * k)) + 2 * room; self.room = room; self.w,''')
sub(f,'self.Y, self.X = (np.mgrid[0:h, 0:w] + .5) / k','self.Y, self.X = (np.mgrid[0:h, 0:w] + .5 - room) / k')
sub(f,'x, y = int(round(x * self.k)), int(round(y * self.k)); h, w = min(o.h, self.h - y)','x, y = int(round(x * self.k)) + self.room, int(round(y * self.k)) + self.room; h, w = min(o.h, self.h - y)')
sub(f,'for x, y in np.floor(p * self.k).astype(int):','for x, y in np.floor(p * self.k).astype(int) + self.room:')
sub(f,'''        """Pixels written out: one letter each, colours by letter."""
''','''        """Pixels written out: one letter each, colours by letter."""
        x, y = x + self.room, y + self.room
''')
sub(f,'''    def clear(self, m):
        self.px[m] = 0
''','''    def clear(self, m):
        self.px[m] = 0

    def cut(self):
        """Does something lie at the edge of the sheet that still needs its line there?"""
        p = self.px.astype(int); return any(((e[:, 3] > 0) & (e[:, :3].sum(1) > 200)).any() for e in (p[0], p[-1], p[:, 0], p[:, -1]))

    def trim(self):
        """Gives back the room that was not needed, the same on all four sides, so that the middle stays the middle."""
        while self.room and not (self.px[0, :, 3].any() or self.px[-1, :, 3].any() or self.px[:, 0, 3].any() or self.px[:, -1, 3].any()):
            self.px = self.px[1:-1, 1:-1]; self.w -= 2; self.h -= 2; self.room -= 1
        return self
''')
sub('art/goods.py','''    s = Sheet(44, 44, PEN, k); f(s); return s
''','''    s = Sheet(44, 44, PEN, k); f(s)
    if s.cut(): s = Sheet(44, 44, PEN, k, int(4 * k + 3)); f(s); s.trim()  # it needs a little more room
    return s
''')
