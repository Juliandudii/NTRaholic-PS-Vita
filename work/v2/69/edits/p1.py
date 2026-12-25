import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
F='art/make_land.py'
sub(F,'(land.py, yard.py, block.py ...).','(land.py, yard.py, block.py, market.py ...).')
sub(F,'numbers and the colours for every time of day.','numbers and the colours for every look of the place: morning, afternoon, evening and night around the flat, evening and midnight around the night market.')
sub(F,'1 = the sprites\' own size, 0 = 1.5 times as large."""\n    def __init__(self, scene, paint, tones, painted, middle, at, unit, near, far, sizes, looks=4, outline=None):\n        self.scene, self.paint, self.tones, self.painted, self.middle, self.at, self.unit, self.near, self.far, self.sizes, self.looks, self.outline = scene, paint, tones, painted, middle, at, unit, near, far, sizes, looks, outline',
 '1 = the sprites\' own size, 0 = 1.5 times as large. looks: how many there are; times: which one belongs to each of the four times of day. outline: what the house hides (see strips()), floor: the height that lies at the world\'s zero."""\n    def __init__(self, scene, paint, tones, painted, middle, at, unit, near, far, sizes, looks=4, times=(0, 1, 2, 3), outline=None, floor=0):\n        self.scene, self.paint, self.tones, self.painted, self.middle, self.at, self.unit, self.near, self.far, self.sizes, self.looks, self.times, self.outline, self.floor = scene, paint, tones, painted, middle, at, unit, near, far, sizes, looks, times, outline, floor')
sub(F,'gravel gravel_l gravel_d pave pave_l pave_d water water_l water_d".split()); CELL = 16','gravel gravel_l gravel_d pave pave_l pave_d pave_j kerb_j brick brick2 brick_j walk_l walk_j line_d back back_l back_d grass grass_l grass_d water water_l water_m water_d water_e mir_a mir_b mir_c mir_w mir_v mir_k mir_n".split()); CELL = 16')
sub(F,'re.sub(r"_[s1-6]$", "", n.split("@")[0]) in GROUND]] = True','re.sub(r"_[s1-6]$", "", re.split(r"[@|]", n)[0]) in GROUND]] = True')
sub(F,'- (p[2] - 300) * land.UP); s, foot','- (p[2] - world.floor) * land.UP); s, foot')
sub(F,'def density(world, size):','''def edge(strips):
    """The line where the house meets what lies around it: down its left end, along its foot and up its right end (not along the roof)."""
    return [(s[0], s[2]) for s in strips[:1]] + [(s[0], s[4]) for s in strips[:1]] + [(s[1], s[5]) for s in strips] + [(s[1], s[3]) for s in strips[-1:]]


def density(world, size):''')
sub(F,'(0, 1, 2, 3, 4), outline=lambda: block.outline(True)),','(0, 1, 2, 3, 4), outline=lambda: block.outline(True), floor=300),')
sub(F,'(0, 1, 2, 3, 4, 5), outline=lambda: block.outline(False))]','(0, 1, 2, 3, 4, 5), outline=lambda: block.outline(False), floor=300),\n            World("market", market.draw, market.tones, (-2916, -972, 3888, 3402), (-1850, -250, 2850, 2450), market.AT[:2], market.AT[2], 1.5, 9, (0, 1, 2, 3, 4), looks=2, times=(1, 1, 0, 1))]')
sub(F,'    import block\n    return','    import block, market\n    return')
sub(F,'"<16s2ff4f4f2f4II", w.scene.encode(), *w.at, w.unit, *w.painted, *w.middle, w.near, w.far, *flat, len(sizes))','"<16s2ff4f4f2f4B4II", w.scene.encode(), *w.at, w.unit, *w.painted, *w.middle, w.near, w.far, *w.times, *flat, len(sizes))')
sub(F,'for v in house) + struct.pack("<IIII", CELL','for v in house); line = edge(house); body += struct.pack("<I", len(line)) + b"".join(struct.pack("<2f", *v) for v in line) + struct.pack("<IIII", CELL')
sub(F,'info = b"LAND" + struct.pack("<III", 2,','info = b"LAND" + struct.pack("<III", 3,')
