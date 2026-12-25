# adds a place to hidden.npz: hidden2.py <name> <x of the cut-out's zero> <y> <cut-out> ...   (only yes and no, nothing of the pictures themselves)
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None; f='/home/user/ntraholic-vita-port/port/art/hidden.npz'; name=sys.argv[1]; ox,oy=[float(v) for v in sys.argv[2:4]]; m=None
for p in sys.argv[4:]:
    a=np.asarray(Image.open(p).getchannel('A'))>=254; m=a if m is None else m&a
q=m.copy()
for d in (1,2,3): q[d:]&=m[:-d]; q[:-d]&=m[d:]; q[:,d:]&=m[:,:-d]; q[:,:-d]&=m[:,d:]
s=8; H,W=q.shape[0]//s,q.shape[1]//s; g=q[:H*s,:W*s].reshape(H,s,W,s).all((1,3)); old=dict(np.load(f)); old[name]=g; old[name+'_at']=np.array([-ox,-oy,s],float).round().astype(int); np.savez_compressed(f,**old); print(name,g.shape,round(g.mean(),3),list(old))
