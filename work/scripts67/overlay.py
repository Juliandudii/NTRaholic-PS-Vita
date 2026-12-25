# overlay.py <out> <place b|h> <time,time..> <x0,y0,x1,y1 in pixels of the place's cut-out> <scale> [fine]: the drawn surroundings with the real place on top
import sys, os, time as clock
sys.path.insert(0, '/home/user/ntraholic-vita-port/port/art')
import numpy as np, block, land
from multiprocessing import Pool
from PIL import Image
S = '/tmp/claude-0/s/686048721286/scratchpad/'; out, place, times, box, k = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(',')], [float(v) for v in sys.argv[4].split(',')], float(sys.argv[5]); fine = len(sys.argv) > 6
if __name__ == '__main__':
    ox, oy = (58, 604.5) if place == 'b' else (247.4, 1461.1); t = block.tones(); b = (box[0] - ox, box[1] - oy, box[2] - ox, box[3] - oy); a0 = clock.time()
    if fine:  # painted at the sprites' own size, then made smaller like the stored pictures
        n = land.PART; W, H = int(-(-(b[2] - b[0]) // n) * n), int(-(-(b[3] - b[1]) // n) * n); p = block.draw((b[0] - 8, b[1] - 8, b[0] + W + 8, b[1] + H + 8), 1.0, place == 'h', t); print('painted', round(clock.time() - a0, 1)); px = p.px[:H + 16, :W + 16]
        q = round(n * k) / n; print('scale', q)
        with Pool(4) as pool: looks = land.sized(px, t, q, pool=pool)
        k = q; w, h = round((box[2] - box[0]) * k), round((box[3] - box[1]) * k); looks = looks[:, :h, :w]
    else:
        p = block.draw(b, k, place == 'h', t); looks = [np.clip(t.colours(l)[p.px] + .5, 0, 255).astype(np.uint8) for l in range(4)]
    for time in times:
        z = looks[time].astype(np.float32); h, w = z.shape[:2]; c = Image.open(f'{S}v2/69/cut/{place}{time}_cut.png'); x0, y0, x1, y1 = [int(v) for v in box]; g = Image.new('RGBA', (x1 - x0, y1 - y0)); g.paste(c, (-x0, -y0)); q = np.asarray(g).astype(np.float32); q[..., :3] *= q[..., 3:] / 255; pr = Image.merge('RGBA', [Image.fromarray(q[..., i]).resize((w, h), Image.BOX if k < 1 else Image.BICUBIC).convert('L') for i in range(4)])
        q = np.asarray(pr).astype(np.float32); r = q[..., :3] + z * (1 - q[..., 3:] / 255); Image.fromarray(np.clip(r + .5, 0, 255).astype(np.uint8)).save(out.replace('%', str(time)))
    print((w, h), round(clock.time() - a0, 1), 's')
