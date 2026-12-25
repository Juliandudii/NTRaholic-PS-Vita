# how many visible pixels lie outside a sprite's outline, and how close the outline comes to them
import sys,json,glob,random,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts')
import getpic as g
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
S='/tmp/claude-0/s/686048721286/scratchpad/'
def one(s):
    p=g.get(s['tf'],s['tp']); H,W=p.shape[:2]; x0,y0,x1,y1=s['box']; x0=int(max(0,x0-3)); y0=int(max(0,y0-3)); x1=int(min(W,x1+4)); y1=int(min(H,y1+4))
    a=p[H-y1:H-y0,x0:x1,3]; Z=4; im=Image.new('L',((x1-x0)*Z,(y1-y0)*Z)); d=ImageDraw.Draw(im); X=[(v-x0)*Z for v in s['x']]; Y=[(y1-v)*Z for v in s['y']]; ix=s['ix']
    for i in range(0,len(ix),3): d.polygon([(X[k],Y[k]) for k in ix[i:i+3]],fill=255)
    m=np.asarray(im.resize((x1-x0,y1-y0),Image.BOX)).astype(int); vis=a>24; cut=vis&(m<250); hard=vis&(m<128)
    # opaque pixels whose neighbour outside the outline is less than one pixel away
    pad=np.pad(m,1,constant_values=0); nb=np.minimum.reduce([pad[:-2,1:-1],pad[2:,1:-1],pad[1:-1,:-2],pad[1:-1,2:]]); edge=vis&(nb<250)
    return s['pid'],int(vis.sum()),int(cut.sum()),int(hard.sum()),int(edge.sum()),x1-x0,y1-y0
if __name__=='__main__':
    L=[]
    for f in glob.glob(S+'v2/geom_*.json'): L+=json.load(open(f))
    random.seed(1); L=[s for s in L if s['nv']>4 and (s['box'][2]-s['box'][0])*(s['box'][3]-s['box'][1])<3e6]; L=random.sample(L,400)
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(one,L,chunksize=8))
    r=[x for x in r if x[1]]; c=np.array([x[2]/x[1] for x in r]); h=np.array([x[3]/x[1] for x in r]); e=np.array([x[4]/(2*(x[5]+x[6])) for x in r])
    print(len(r),'share of visible pixels cut 50/90/99 %',np.percentile(c,[50,90,99]).round(5),'more than half cut',np.percentile(h,[50,90,99]).round(5),'touching the outline, per length of the outline',np.percentile(e,[50,90]).round(3)); print('sprites with any pixel mostly cut',int((h>0).sum()))
