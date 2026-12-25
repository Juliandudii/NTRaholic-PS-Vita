# the game's own rooms over the painted inn: oi.py <out> <views, painted below: a, b, k, p or -> <inn|bath> <k> <l t r b in scene pixels (as in the cut-outs)>
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art')
import numpy as np, inn
from PIL import Image
out,view,kind=sys.argv[1:4]; k=float(sys.argv[4]); l,t,r,b=[float(v) for v in sys.argv[5:9]]
to=inn.tones(); p=inn.draw((l-712,t+856,r-712,b+856),k,to,kind=='bath'); im=Image.fromarray(np.clip(to.colours(0)[p.px]+.5,0,255).astype(np.uint8)).convert('RGBA')
if view!='-':
    a=Image.open('/tmp/claude-0/s/686048721286/scratchpad/v2/69/cuti/%s_cut.png'%view).crop((int(l+3120),int(t+1530),int(r+3120),int(b+1530))).resize(im.size,Image.LANCZOS); im.alpha_composite(a)
im.convert('RGB').save(out); print(out,im.size)
