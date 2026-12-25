# hidden.npz: where the game's own flat and balcony cover everything behind them (at every time of day), one value for 8 x 8 pixels; made from the exact cut-outs. Only yes and no, nothing of the pictures themselves
import numpy as np
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/'; out={}
for name,p,(ox,oy) in (('balcony','b',(58,604.5)),('home','h',(247.4,1461.1))):
    m=None
    for t in range(4):
        a=np.asarray(Image.open(f'{S}v2/69/cut/{p}{t}_cut.png'))[...,3]>=254; m=a if m is None else m&a
    # keep clear of the edges: 6 pixels
    q=m.copy()
    for d in (1,2,3): q[d:]&=m[:-d]; q[:-d]&=m[d:]; q[:,d:]&=m[:,:-d]; q[:,:-d]&=m[:,d:]
    s=8; H,W=q.shape[0]//s,q.shape[1]//s; g=q[:H*s,:W*s].reshape(H,s,W,s).all((1,3)); out[name]=g; out[name+'_at']=np.array([-ox,-oy,s],float).round().astype(int); print(name,g.shape,g.mean())
np.savez_compressed('/home/user/ntraholic-vita-port/port/art/hidden.npz',**out)
