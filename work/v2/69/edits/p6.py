F='/home/user/ntraholic-vita-port/port/art/inn.py'
s=open(F).read()
def sub(o,n,c=1):
    global s
    assert s.count(o)==c,(s.count(o),o[:90]); s=s.replace(o,n)
# the garden: flat things first, then everything that stands, from far to near; the baths stand in front of it
sub('garden_behind(p); wing(p, closed); bath(p); garden(p); bridge(p, 330, 500)','garden_behind(p); wing(p, closed); garden(p); bath(p); around(p); bridge(p, 330, 500)')
sub('''    order = sorted(ring(1.05, 0), key=lambda v: v[0] + v[1])
    for i, (x, y, _) in enumerate(order): p.rock(x, y, 0, rs.uniform(38, 74), rs.uniform(16, 34), 100 + i)
    p.pines(880, -220, 0, 250, 230, 72); p.lantern_stone(890, 215); p.glow((890, 215, 0), (90, 56), "w")
''','''    for i, (x, y, _) in enumerate(ring(1.05, 0)): put(x, y, p.rock, 0, rs.uniform(38, 74), rs.uniform(16, 34), 100 + i)
    put(880, -220, p.pines, 0, 250, 230, 72)
''')
sub('''    rs = np.random.RandomState(71)
    # paths''','''    rs = np.random.RandomState(71); things = []; put = lambda x, y, what, *a: things.append((x + y, what, (x, y) + a))
    # paths''')
a=s.index('    # trees and stones\n    p.maple(1150'); b=s.index('    # low things around the baths')
s=s[:a]+'''    # trees, stones, lanterns
    for x, y, h, w, q in ((1150, -300, 330, 300, 73), (860, 640, 340, 300, 77), (1130, -1240, 350, 310, 84)): put(x, y, p.maple, 0, h, w, q)
    for x, y, h, w, q in ((1160, 250, 58, 110, 74), (1110, 300, 44, 84, 75), (640, -660, 66, 110, 81), (640, -920, 66, 110, 82), (1120, 600, 60, 120, 78), (1040, 740, 52, 100, 80), (930, -780, 56, 120, 85), (1010, -1010, 60, 120, 86)): put(x, y, p.bush, 0, h, w, q)
    for x, y, w, h, q in ((1196, 180, 80, 44, 76), (1010, 590, 84, 40, 79), (1080, -700, 90, 46, 87), (1130, -760, 60, 28, 88)): put(x, y, p.rock, 0, w, h, q)
    for x, y in ((870, -600), (870, -960), (1200, 310), (1200, 520), (890, 215)): p.glow((x, y, 0), (96, 60), "w"); put(x, y, p.lantern_stone)
    for a0, a1 in ((-2600, 316), (514, 862)):
        for a in np.arange(a0, a1, 162): things.append((1236 + a + 60, lambda q: p.bamboo("x", 1236, q, min(q + 162, a1), 96), (a,)))
    for _, what, a in sorted(things, key=lambda v: v[0]): what(*a)


def around(p):
'''+s[b:]
sub('''    # low things around the baths
    rs = np''','''    """Low stones around the baths."""
    rs = np''')
# the other bank, sorted as well
a=s.index('    for y in (-420, 230, 620, 1330, 2040): p.lamp(BANK + 150'); b=s.index('    for x, s in ((-1700, 1), (-1250, 2)')
s=s[:a]+'''    things = [(BANK + 150 + y, p.lamp, (BANK + 150, y, 270, z)) for y in (-420, 230, 620, 1330, 2040)] + [(BANK + 300 + 640, p.maple, (BANK + 300, 640, z, 330, 300, 94)), (BANK + 280 + 1300, p.bush, (BANK + 280, 1300, z, 70, 130, 98)), (BANK + 290 + 1980, p.maple, (BANK + 290, 1980, z, 320, 290, 99))]
    for x0, x1, y0, y1, h, wall, roof, kind, q in ((2420, 2800, -420, 60, 290, "grey", "roof", "y", 95), (2440, 2860, 760, 1180, 300, "sand", "roof2", "x", 96), (2440, 2820, 1440, 1840, 290, "slate", "roof3", "y", 97)): things.append((x0 + y0 + 320, p.lowered, (z, p.house, x0, x1, y0, y1, h, wall, roof, kind, None, q)))
    for _, what, v in sorted(things, key=lambda v: v[0]): what(*v)
'''+s[b:]
# the drawing takes the box as the game counts it: from the floor of the rooms
sub('p = Inn(t, box, k, "wood_soil");','up = FLOOR * 2.36; p = Inn(t, (box[0], box[1] - up, box[2], box[3] - up), k, "wood_soil");')
sub('t = tones(); up = FLOOR * 2.36; p = draw([box[0], box[1] - up, box[2], box[3] - up], k, t, closed)','t = tones(); p = draw(box, k, t, closed)')
open(F,'w').write(s)
