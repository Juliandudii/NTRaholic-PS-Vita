# corners of the inn's parts, from the exact cut-outs: lines are fitted to the outline (2:1 lines and upright ones). World pixels: cut-out pixel + (-3120, -1530)
import numpy as np
from PIL import Image
D='/tmp/claude-0/s/686048721286/scratchpad/v2/69/cuti/'
for v in 'abkp':
    a=np.asarray(Image.open(D+v+'_cut.png').getchannel('A'))>250; H,W=a.shape; xs=np.nonzero(a.any(0))[0]; top=np.full(W,-1); low=np.full(W,-1)
    for x in xs: q=np.nonzero(a[:,x])[0]; top[x]=q[0]; low[x]=q[-1]
    print('==',v,'x',xs[0]-3120,xs[-1]-3120)
    for name,y in (('top',top),('low',low)):
        # pieces with the same slope
        out=[]; x=xs[0]
        while x<xs[-1]-30:
            best=None
            for s in (.5,-.5,0):
                c=y[x]-s*x; q=np.arange(x,xs[-1]+1); ok=np.abs(y[q]-s*q-c)<=3; n=len(q) if ok.all() else int(np.argmin(ok)); best=max(best or (0,0,0),(n,s,c))
            n,s,c=best
            if n>60: q=np.arange(x,x+n); c=np.median(y[q]-s*q); out.append((x-3120,x+n-1-3120,s,round(c+s*x-1530,1),round(c+s*(x+n-1)-1530,1))); x+=n
            else: x+=4
        print(name,out)
    for x in (xs[0],xs[-1]): q=np.nonzero(a[:,x])[0]; print('upright at',x-3120,q[0]-1530,q[-1]-1530)
