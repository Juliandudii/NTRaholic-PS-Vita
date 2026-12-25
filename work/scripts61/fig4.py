import sys; sys.path[:0]=['/tmp/claude-0/s/686048721286/scratchpad/scripts','/home/user/ntraholic-vita-port/converter']
import getpic, pictures as pic, numpy as np, redraw as R, time
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/'
bg=np.array([170,190,180],np.float32)
def on(x): x=x.astype(np.float32); return (x[:,:,:3]+bg*(1-x[:,:,3:4]/255)).clip(0,255).astype(np.uint8)
for pid in (1085,482,1369):
    a=pic.premultiply(getpic.get('resources.assets',pid)); h,w=a.shape[:2]; t=time.time(); o=R.Outlines(a); t1=time.time(); print(pid,w,h,'usable',o.usable,len(o.colour),'pieces',sum(o.count),'%.2f s'%(t1-t),end=' ')
    for f in (3,1.3,.5):
        t=time.time(); x=o.draw(round(w*f),round(h*f)); print('x%g %.2f s'%(f,time.time()-t),end=' ')
        if pid==1085 and f==3: Image.fromarray(on(x)).save(S+'v2/61/fig/r3.png')
    x=o.draw(w,h); print('difference to the original at the same size: %.2f, worst %d'%(np.abs(x.astype(int)-a).mean(),np.abs(x.astype(int)-a).max()))
