# lines.py: the player's figure in the sizes of the usual and the farthest view, with different line widths, as the console shows it
import sys, time; sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import numpy as np, convert as c, pictures as pic, redraw
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/'; G=open(S+'G.txt').read().strip()
def show(px, s, k, bg): # a stored picture of scale s drawn with k screen pixels per original one, bilinear like the console
    h,w=px.shape[:2]; W,H=int(w/s*k),int(h/s*k); x=(np.arange(W)+.37)/k*s-.5; y=(np.arange(H)+.61)/k*s-.5; x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=(x-x0)[None,:,None]; fy=(y-y0)[:,None,None]
    q=np.pad(px.astype(np.float32),((1,2),(1,2),(0,0))); g=lambda a,b: q[np.clip(y0+a+1,0,h+1)][:,np.clip(x0+b+1,0,w+1)]
    o=(g(0,0)*(1-fx)+g(0,1)*fx)*(1-fy)+(g(1,0)*(1-fx)+g(1,1)*fx)*fy; return np.clip(o[:,:,:3]+(255-o[:,:,3:4])/255*np.array(bg),0,255).astype(np.uint8)
def main(number, crop, ks, out, zoom):
    w,h,wrap,px=c.pixels(G,'resources.assets',number); x,y,cw,ch=crop; t=time.time(); o=redraw.Outlines(pic.premultiply(pic.surroundings(px,x,y,cw,ch)),pic.RIM); print('outlines %.2f s'%(time.time()-t), len(o.X),'borders')
    rows=[]
    for s,k in ks:
        r=[]
        for line in (0,.9,1.1,1.3): t=time.time(); p=o.draw(round(cw*s),round(ch*s),line); r.append(show(p,s,k,(205,180,130))[::-1]); 
        r=np.concatenate(r,1); z=max(1,round(zoom/k*ks[0][1])); rows.append(np.repeat(np.repeat(r,z,0),z,1)); print(s,k,'%.2f s'%(time.time()-t),r.shape)
    W=max(r.shape[1] for r in rows); rows=[np.pad(r,((0,6),(0,W-r.shape[1]),(0,0))) for r in rows]; Image.fromarray(np.concatenate(rows,0)).save(out)
main(1085,(57,0,133,415),[(.9193,.742),(.2724,.225)],S+'v2/61/lines.png',2)
