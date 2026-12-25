"""crops.py <out> <columns> <scale> <x0,y0,x1,y1> <pictures...>: the same part of several pictures side by side"""
import sys
from PIL import Image, ImageDraw
out, cols, scale, box = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), tuple(map(int, sys.argv[4].split(','))); names = sys.argv[5:]
w, h = int((box[2] - box[0]) * scale), int((box[3] - box[1]) * scale); rows = (len(names) + cols - 1) // cols; o = Image.new('RGB', (cols * (w + 6), rows * (h + 18)), (40, 20, 40)); d = ImageDraw.Draw(o)
for i, n in enumerate(names):
    p = Image.open(n).convert('RGB').crop(box); p = p.resize((w, h), 0 if scale >= 1 else 1); x, y = i % cols * (w + 6), i // cols * (h + 18); o.paste(p, (x, y)); d.text((x + 4, y + h + 3), n.split('/')[-1], fill=(255, 220, 240))
o.save(out)
