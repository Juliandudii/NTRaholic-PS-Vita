"""look.py <module> <out.png> <zoom> [names...]: drawings of a module of port/art enlarged without smoothing, on the grey of the balcony"""
import sys, importlib
sys.path.insert(0, '/home/user/ntraholic-vita-port/port/art')
from PIL import Image
m = importlib.import_module(sys.argv[1]); out, zoom, names = sys.argv[2], int(sys.argv[3]), sys.argv[4:]
W = 1880; x = y = row = 10; row = 0; im = Image.new('RGB', (W, 4000), (150, 152, 146))
for n in names or list(m.JOBS):
    s = m.JOBS[n](); p = s.image(); p = p.resize((p.width * zoom, p.height * zoom), Image.NEAREST)
    if x + p.width > W: x = 10; y += row + 12; row = 0
    im.paste(p, (x, y), p); x += p.width + 12; row = max(row, p.height)
im.crop((0, 0, W, min(4000, y + row + 10))).save(out); print(im.size, y + row + 10)
