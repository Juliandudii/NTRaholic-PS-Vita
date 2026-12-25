# compares the pictures of two folders by numbers
import os, sys
from PIL import Image, ImageChops
a, b = sys.argv[1:3]; A = {f for f in os.listdir(a) if f.endswith(('.png', '.ppm', '.bmp'))}; B = {f for f in os.listdir(b) if f.endswith(('.png', '.ppm', '.bmp'))}
same = 0; bad = []
for f in sorted(A & B):
    x, y = Image.open(os.path.join(a, f)).convert('RGB'), Image.open(os.path.join(b, f)).convert('RGB')
    d = ImageChops.difference(x, y) if x.size == y.size else None; box = d.getbbox() if d else (0, 0, 0, 0)
    if box is None: same += 1; continue
    e = [max(p) for p in d.getdata()] if d else [255]; bad.append('%s: %d pixels, %d at most, in %s' % (f, sum(v > 0 for v in e), max(e), box))
print(len(A), 'and', len(B), 'pictures;', same, 'the same,', len(bad), 'different', '; '.join(bad[:int(sys.argv[3]) if len(sys.argv) > 3 else 4]))
