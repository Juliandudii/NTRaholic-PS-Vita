# the drawing alone at the sprites' own size: several pieces side by side, to judge the details
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art')
import numpy as np, block, land
from PIL import Image
from multiprocessing import Pool
def one(a):
    c,home,look,k=a; t=block.tones(); w,h=int(640/k),int(520/k); p=block.draw((c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2),k,home,t); return np.clip(t.colours(look)[p.px]+.5,0,255).astype(np.uint8)[:520,:640]
if __name__=='__main__':
    out=sys.argv[1]; k=float(sys.argv[2]); look=int(sys.argv[3]); home=sys.argv[4]=='home'; cs=[tuple(float(v) for v in a.split(',')) for a in sys.argv[5:]]
    with Pool(4) as p: r=p.map(one,[(c,home,look,k) for c in cs])
    n=3; m=-(-len(r)//n); o=Image.new('RGB',(n*646,m*526),(255,255,255))
    for i,a in enumerate(r): o.paste(Image.fromarray(a),((i%n)*646,(i//n)*526))
    o.save(out)
