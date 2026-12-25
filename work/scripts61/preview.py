"""preview.py <folder with the pictures> <out.png>: twelve harmless screens on one sheet"""
import sys, os
from PIL import Image, ImageDraw
d, out = sys.argv[1:3]
names = ["title", "settings", "saves", "room", "stocks", "items", "street", "balcony", "ride", "pause", "story", "controls"]
w, h, g = 640, 362, 14
im = Image.new("RGB", (3 * w + 4 * g, 4 * h + 5 * g), (27, 10, 24))
for i, n in enumerate(names):
    p = Image.open(os.path.join(d, n + ".png")).convert("RGB").resize((w, h), Image.LANCZOS)
    im.paste(p, (g + i % 3 * (w + g), g + i // 3 * (h + g)))
im.save(out)
print(im.size)
