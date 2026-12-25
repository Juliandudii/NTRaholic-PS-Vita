import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
P='art/props.py'
sub(P,'''        mid = h * (.5 + .07 * wave(2, 1.1))
        def lens(a0, a1, at, thick, power=.8):  # from a0 to a1 of the length, pointed at both ends, each edge with waves of its own
            u = np.clip((x - a0) / (a1 - a0), 0, 1); e = (4 * u * (1 - u)) ** power * thick * h; c = mid + at * h; up, low = c - e * (1 + .34 * wave(4, 2.3)), c + e * (.72 + .26 * wave(3, 1.9)); return np.clip(y - up + .5, 0, 1) * np.clip(low - y + .5, 0, 1) * (e > .3)
        one = np.maximum(lens(0, 1, 0, .34), np.maximum(lens(.04, .46, -.27, .07), lens(.5, .97, .29, .08))); two = lens(.09, .9, .01, .22); three = lens(.24, .76, .0, .115); a = .36 * one + .34 * two * one + .30 * three * two * one''',
'''        mid = h * (.5 + .05 * wave(2, 1.0)); soft = 9 * scale
        def lens(a0, a1, at, thick, power=.62):  # from a0 to a1 of the length, thinner towards both ends, each edge with slow waves of its own
            u = np.clip((x - a0) / (a1 - a0), 0, 1); e = (4 * u * (1 - u)) ** power * thick * h; c = mid + at * h; up, low = c - e * (1 + .30 * wave(3, 1.6)), c + e * (.8 + .24 * wave(3, 1.3)); f = lambda d: (lambda q: q * q * (3 - 2 * q))(np.clip(d / soft, 0, 1)); return f(y - up) * f(low - y)
        a = .38 * np.maximum(lens(0, 1, 0, .40), lens(.42, .98, .20, .22)) + .34 * lens(.07, .93, -.02, .29) + .28 * lens(.2, .82, .0, .18)''')
sub(P,'"veil0": lambda: Veil(71, 1040, 104), "veil1": lambda: Veil(72, 820, 84), "veil2": lambda: Veil(73, 1240, 124), ','"veil0": lambda: Veil(71, 980, 190), "veil1": lambda: Veil(72, 760, 150), "veil2": lambda: Veil(73, 1180, 230), ')
sub(P,"three steps of one weak white, so that they take on the colours of what lies below.","three weak layers with soft borders, so that they take on the colours of what lies below.")
