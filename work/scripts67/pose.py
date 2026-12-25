"""pose.py <out.png> [zoom]: the cat's poses put together from their parts, to find where they belong"""
import sys; sys.path.insert(0, '/home/user/ntraholic-vita-port/port/art')
import numpy as np, outdoors as o
from sprite import *
out, zoom = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4
def rail(s, x0, y0):   # the railing's top: a band that goes down to the right, one step for two
    for x in range(s.w):
        y = y0 + (x - x0) * .5; s.fill(s.rect(x, y - 9, 1.01, 16), rgb("585860")); s.fill(s.rect(x, y + 7, 1.01, 18), rgb("3b3b47")); s.fill(s.rect(x, y - 10, 1.01, 1), PEN)
def scene(f):
    s = Sheet(200, 200); s.fill(s.rect(-1, -1, 300, 300), rgb("96988f")); f(s); return s
J = o.JOBS
def put(s, name, at, pin, dx=0, dy=0): s.paste(J[name](), at[0] - pin[0] + dx, at[1] - pin[1] + dy)
AT = (90, 130); BODY = (36, 111)
def sit(body="cat_body", head="cat_head", tail=2, look=(0, 0)):
    def f(s):
        rail(s, *AT); put(s, f"cat_tail{tail}", AT, (BODY[0] - 64, BODY[1] - 92)); put(s, body, AT, BODY); put(s, head, AT, (BODY[0] - 13, BODY[1] + 1), *look)
    return f
EAT = (46, 85)
def eat(food, nod):
    def f(s):
        rail(s, *AT); put(s, "cat_tail1", AT, (EAT[0] - 84, EAT[1] - 80)); put(s, "cat_eat", AT, EAT); put(s, "cat_bowl%d" % food, AT, (EAT[0] + 4, EAT[1] - 45)); put(s, "cat_head_shut", AT, (EAT[0] - 1, EAT[1] - 9 - nod))
    return f
def sleep(s): rail(s, *AT); put(s, "cat_sleep", AT, (46, 74))
shots = [sit(), sit(look=(-3, 1)), sit("cat_paw1", "cat_head_up", 4, (-1, 0)), sit("cat_paw2", "cat_head_up", 0, (-2, -1)), sit("cat_body", "cat_head_shy", 2), eat(1, 0), eat(2, 3), sleep]
ims = [scene(f).image().convert("RGB") for f in shots]; ims = [i.resize((i.width * zoom, i.height * zoom), Image.NEAREST) for i in ims]; n = 4; W = ims[0].width; H = ims[0].height
sheet = Image.new("RGB", (W * n, H * ((len(ims) + n - 1) // n)))
for k, i in enumerate(ims): sheet.paste(i, (k % n * W, k // n * H))
sheet.save(out)
