import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/sprite.py'
sub(f,'''        o = redraw.Outlines(a, 4); assert o.usable, "too many colours"; p = o.draw(w, h, line).astype(np.float32);''','''        o = redraw.Outlines(a, 4); side = 0
        if not o.usable and (w, h) == (self.w, self.h):          # the converter takes a colour with only a few points for dirt: here it gets some more of each beside the picture
            tones = np.unique(a.reshape(-1, 4), axis=0); tones = tones[tones[:, 3] > 0]; side = 8 + 12 * len(tones); more = np.zeros((a.shape[0], side, 4), np.uint8)
            for i, c in enumerate(tones): more[6:-6, 8 + 12 * i:16 + 12 * i] = c
            o = redraw.Outlines(np.hstack([a, more]), 4)
        assert o.usable, "too many colours"; p = o.draw(w + side, h, line)[:, :w].astype(np.float32);''')
