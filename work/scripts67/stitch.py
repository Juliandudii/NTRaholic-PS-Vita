# writes the scripts that photograph a place piece by piece at one screen pixel per sprite pixel, on black and on white, and joins the pieces to a picture with transparency
import sys, os
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
import numpy as np
PLACES = {'b': (3, .01, [-2.7, 6.9, 16.5], [2.9, -2.5, -7.9]), 'h': (2, .015, [-13.4 + 14.4 * i for i in range(4)], [14.4 - 8.1 * i for i in range(5)])}
what, place, t, d = sys.argv[1:5]; scene, unit, xs, ys = PLACES[place]; size = 270 * unit; t = int(t)
if what == 'write':
    for c in ('000000', 'ffffff'):
        o = ['20 load 2', f'454 state time {t}']; f = 470
        if scene != 2: o.append(f'{f} scene {scene}')
        for k, h in enumerate(('sprite/real_sprite/chiho_home_ppl', 'All UI', 'background') if scene == 2 else ('background', 'UI')): o.append(f'{760 + k} hide {h}')
        f = 800
        for j, y in enumerate(ys):
            for i, x in enumerate(xs): o += [f'{f} cam {x:.4f} {y:.4f} {size:.4f}', f'{f + 6} shot {place}{t}_{c[0]}_{j}{i}']; f += 8
        o.append(f'{f + 4} quit'); open(f'{d}/{place}{t}{c[0]}.txt', 'w').write('\n'.join(o) + '\n')
else:
    W, H = 960, 540; a = []
    for c in '0f':
        im = np.zeros((H * len(ys), W * len(xs), 3), np.float32)
        for j in range(len(ys)):
            for i in range(len(xs)): im[j * H:(j + 1) * H, i * W:(i + 1) * W] = np.asarray(Image.open(f'{d}/{place}{t}_{c}_{j}{i}.png').convert('RGB'), np.float32)[2:542]
        a.append(im)
    al = 1 - (a[1] - a[0]).mean(2) / 255; al = np.clip(al, 0, 1); rgb = np.where(al[..., None] > .004, a[0] / np.maximum(al[..., None], .004), 0)
    o = np.dstack([np.clip(rgb + .5, 0, 255), np.round(al * 255)]).astype(np.uint8); Image.fromarray(o).save(f'{d}/{place}{t}_cut.png'); ox, oy = xs[0] / unit - W / 2, -ys[0] / unit - H / 2
    print(place, t, o.shape, 'left upper corner in pixels of the place (y downwards)', round(ox, 2), round(oy, 2), 'solid', round((al > .99).mean(), 3), 'half', round(((al > .01) & (al < .99)).mean(), 3))
