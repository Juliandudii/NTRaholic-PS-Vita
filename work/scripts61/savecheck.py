# savecheck.py <folder> [folder with the pictures of the older program]: are all pictures of saves whole?
import os, struct, sys
from PIL import Image, ImageChops
H = struct.calcsize('<4siiiqq')
def pics(d):
    o = {}
    for f in sorted(os.listdir(d)):
        if 'picture' not in f: continue
        b = open(os.path.join(d, f), 'rb').read()
        if b[:4] != b'NTSP' or len(b) < H + 92*52*3 + 384*216*3: o[f] = None; continue
        o[f] = (struct.unpack_from('<4siiiqq', b), Image.frombytes('RGB', (92, 52), b[H:H+92*52*3]), Image.frombytes('RGB', (384, 216), b[H+92*52*3:H+92*52*3+384*216*3]), len(b))
    return o
def diff(a, b): v = ImageChops.difference(a, b).tobytes(); return sum(v) / len(v)
a = pics(sys.argv[1]); b = pics(sys.argv[2]) if len(sys.argv) > 2 else {}
for f in a:
    if not a[f]: print('  ', f, 'DAMAGED'); continue
    h, s, l, n = a[f]; dark = max(max(l.crop((0, y, 384, y + 8)).tobytes()) for y in range(0, 216, 8)); worst = min(max(l.crop((0, y, 384, y + 8)).tobytes()) for y in range(0, 216, 8))
    t = '   %s day %d: %d bytes, small against large %.2f, darkest strip up to %d' % (f, h[2], n, diff(s, l.resize((92, 52), Image.BOX)), worst)
    if b.get(f): t += '; against the older program %.2f' % diff(l, b[f][2])
    print(t)
for f in b:
    if f not in a: print('   only the older program has', f)
