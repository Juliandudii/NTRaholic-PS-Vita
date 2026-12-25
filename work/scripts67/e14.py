import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/sprite.py'
sub(f,"for i in range(len(points) - 1) for t in np.linspace(0, 1, 120)])","for i in range(len(points) - 1) for t in np.linspace(0, 1, max(120, int(3 * self.k * np.hypot(*np.subtract(points[i + 1][:2], points[i][:2])))))])")
sub(f,"p = curve(points, False, steps=24); m = np.zeros","p = curve(points, False, steps=max(24, int(max(np.hypot(*np.subtract(a[:2], b[:2])) for a, b in zip(points, points[1:]))))); m = np.zeros")
f='art/props.py'
sub(f,'''inside = s.poly([at(5, 5, 172), at(79, 5, 172), at(79, 5, 81), at(79, 79, 81), at(5, 79, 81), at(5, 79, 172)]); q = random.Random(20 + step)
    for row in range(6):
        for i in range(9 - row % 2):
            x, y = 14 + i * 20 + (10 if row % 2 else 0) + z.uniform(-3, 3), 0; c, t = z.randrange(6), z.uniform(-70, 70); d = abs(x - 94); low = 148 + (76 - d) / 2; y = low - 68 + row * 13 + z.uniform(-3, 3)
            if step: x += q.uniform(-3, 3); y -= q.uniform(0, 7); t += q.uniform(-40, 40)
            if y < low + 6: ball(s, x, y, 11, DYES[c], t)
    s.clear(~inside); return s''','''inside = s.poly([at(5, 5, 172), at(79, 5, 172), at(79, 5, 81), at(79, 79, 81), at(5, 79, 81), at(5, 79, 172)]); q = random.Random(20 + step)
    for row in range(10):
        for i in range(10):
            x, c, t = 6 + i * 20 + (10 if row % 2 else 0) + z.uniform(-3, 3), z.randrange(6), z.uniform(-70, 70); d = abs(x - 94); y = 76 + row * 13 + z.uniform(-3, 3)  # from the back to the front, on a level between the glass's four sides
            if y < 74 + d / 2 + z.uniform(-4, 4) or y > 192 - d / 2: continue
            if step: x += q.uniform(-3, 3); y -= q.uniform(0, 7); t += q.uniform(-40, 40)
            ball(s, x, y, 11, DYES[c], t)
    s.clear(~inside); return s''')
sub(f,'''    """An arcade machine, 128 x 208."""
    s = Sheet(128, 208); at = s.iso(68, 78); W, D = 52, 60; side = lambda x: [at(x, 0, 0), at(x, 0, 74), at(x, 0, 74)]
    prof = [(0, 0), (0, 78), (14, 78), (14, 70), (52, 64), (60, 48), (60, 0)]  # seen from the side: how far to the front, how high
    s.box(at, 0, 0, 0, W, D, 48, DARK[1], VIOLET[1], VIOLET[2]); m, l, r = s.box(at, 0, 0, 0, W, 30, 130, VIOLET[0], VIOLET[1], VIOLET[2]); desk''','''    """An arcade machine, 118 x 192."""
    s = Sheet(118, 192); at = s.iso(62, 133); W, D = 52, 60; s.box(at, 0, 0, 0, W, 30, 130, VIOLET[0], VIOLET[1], VIOLET[2]); s.box(at, 0, 30, 0, W, D - 30, 48, DARK[1], VIOLET[1], VIOLET[2]); desk''')
