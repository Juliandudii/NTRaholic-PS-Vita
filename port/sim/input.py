"""Turns readable lines into the input list of the simulated console. usage: python input.py <list>
    60 tap 960 865            touch at tick 60; positions are those of the game, 1920x1080 from the top left
    90 hold 960 540 30        touch for 30 ticks
    120 press cross 3         button for 3 ticks: cross circle triangle square l r up down left right start select, or two: l+r
    200 stick l 0.5 -1 20     left (l) or right (r) stick for 20 ticks, -1 to 1"""
import sys

BUTTONS = dict(select=1, start=8, up=0x10, right=0x20, down=0x40, left=0x80, l=0x100, r=0x200, triangle=0x1000, circle=0x2000, cross=0x4000, square=0x8000)
REST = (128, 128)
events = []
for line in open(sys.argv[1], encoding="utf-8"):
    a = line.split("#")[0].split()
    if len(a) < 3:
        continue
    t, what = int(a[0]), a[1]
    if what in ("tap", "hold"):
        n = int(a[4]) if len(a) > 4 else 4
        events += [(t, "touch", (1, int(a[2]), int(a[3]) + 4), True), (t + n, "touch", (0, 0, 0), True)]
    elif what == "press":
        n = int(a[3]) if len(a) > 3 else 3
        for k in a[2].split("+"):
            events += [(t, "button", BUTTONS[k], True), (t + n, "button", BUTTONS[k], False)]
    elif what == "stick":
        events += [(t, a[2], tuple(max(0, min(255, round(127.5 + float(q) * 127.5))) for q in a[3:5]), True), (t + int(a[5]), a[2], REST, True)]
    else:
        sys.exit(f"unknown line: {line.strip()}")

held, now, out = 0, {"l": REST, "r": REST, "touch": (0, 0, 0)}, {}
for t, what, value, on in sorted(events, key=lambda e: e[0]):
    if what == "button":
        held = held | value if on else held & ~value
    else:
        now[what] = value
    out[t] = " ".join(map(str, (t, hex(held)) + now["l"] + now["r"] + now["touch"]))
if out:
    print("\n".join(out[t] for t in sorted(out)))
