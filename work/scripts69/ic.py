# details of the painted inn as the game will show them (with redrawn lines): ic.py <inn|bath> <k> <name l t r b, counted from the rooms' floor> ...
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art')
import numpy as np, inn, land
from multiprocessing import Pool
from PIL import Image
kind=sys.argv[1]; k=float(sys.argv[2])
def one(q):
    n,l,t,r,b=q[0],*[float(v) for v in q[1:]]; to=inn.tones(); p=inn.draw((l-8,t-8,r+8,b+8),1.0,to,kind=='bath'); px=p.px[:int(b-t)+16,:int(r-l)+16]; o=land.shrunk(px,to,round((r-l)*k),round((b-t)*k),8)[0]; Image.fromarray(np.clip(o+.5,0,255).astype(np.uint8)).save(f'/tmp/claude-0/s/686048721286/scratchpad/v2/69/in/{n}.png'); print(n,o.shape)
a=sys.argv[3:]; Pool(4).map(one,[a[i:i+5] for i in range(0,len(a),5)],1)
