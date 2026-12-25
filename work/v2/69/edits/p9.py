import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
M='art/make_land.py'; I='art/inn.py'
sub(M,'''        return [], -1e9
    at = lambda''','''        return [], -1e9, []
    at = lambda''')
sub(M,'s, foot = world.outline(); out = []','s, foot, *line = world.outline(); out = []')
sub(M,'    f = at(foot); return out, f[1] - f[0] / 2\n','    f = at(foot); return out, f[1] - f[0] / 2, [at(p) for p in line[0]] if line else edge(out)\n')
sub(M,'house, foot = strips(w); ','house, foot, line = strips(w); ')
sub(M,'for v in house); line = edge(house); body += ','for v in house); body += ')
s=open(P+I).read(); a=s.index('def outline(closed):'); b=s.index('if __name__ == "__main__":')
s=s[:a]+'''def outline(closed):
    """What the wing hides of the things behind it, in upright strips from left to right (see block.outline), and a point on the foot of its end wall. With the roof on, the baths belong to it: the game shows
    its own there. Strips with the same ends lie one below the other: from the garden's side one looks at the yard between the wing and the cloths of the baths. Last the line around all of it."""
    a = lambda x, y: (x - y) * 1.93; foot = ((0, END, 0), (FRONT, END, 0)); front = ((FRONT, END, 0), (FRONT, 0, 0))
    if not closed: h = FLOOR - 8; left, back = ((0, END, h), (0, 0, h)), ((0, 0, h), (FRONT, 0, h)); return [(a(0, END), a(FRONT, END), left, foot), (a(FRONT, END), a(0, 0), left, front), (a(0, 0), a(FRONT, 0), back, front)], foot[0]
    m = FRONT / 2; e, r = FLOOR + 170, FLOOR + 399; y0, y1 = -46, END + 46; x0, x1, b0, b1 = BATH; h = 218; ridge = ((m, y1, r), (m, y0, r)); slope = ((m, y0, r), (FRONT + 66, y0, e)); low, side = ((x0, b1, 0), (x1, b1, 0)), ((x1, b1, 0), (x1, b0, 0)); cloth = ((x0, b0, h), (x1, b0, h))
    c = ((2 * x0) * land.DOWN - (x0 + b0 - (x0 - b0)) * land.DOWN + h * land.UP) / (2 * land.DOWN) * land.ALONG         # where the top of the cloths crosses the foot of the wing
    return ([(a(-66, y1), a(m, y1), ((-66, y1, e), (m, y1, r)), foot), (a(m, y1), a(x0, b1), ridge, foot), (a(x0, b1), a(x1, b1), ridge, low), (a(x1, b1), c, ridge, side), (c, a(x1, b0), ridge, front), (c, a(x1, b0), cloth, side), (a(x1, b0), a(m, y0), ridge, front), (a(m, y0), a(FRONT + 66, y0), slope, front)],
            foot[0], [(-66, y1, e), (0, END, 0), (x0, b1, 0), (x1, b1, 0), (x1, b0, 0), (x1, b0, h), (x0, x0 - c / land.ALONG, 0), (FRONT, 0, 0), (FRONT + 66, y0, e)])


'''+s[b:]; open(P+I,'w').write(s)
