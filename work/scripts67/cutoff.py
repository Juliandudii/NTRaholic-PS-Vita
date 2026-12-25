# which drawings are cut off at the edge of their canvas: painted points on its outermost rows and columns that are not outline
import sys, numpy as np
sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import outdoors, goods, props, tabletop, games
from multiprocessing import get_context
def one(j):
    m,n=j; s=getattr(sys.modules[m],'JOBS')[n](); a=np.asarray(getattr(s,'px',np.zeros((4,4,4),np.uint8))); e=[a[0],a[-1],a[:,0],a[:,-1]]; dark=lambda c:(c[:,:3].astype(int).sum(1)<250); return m,n,a.shape[1],a.shape[0],[int(((x[:,3]>128)&~dark(x)).sum()) for x in e]
if __name__=='__main__':
    jobs=[(m,n) for m in ('outdoors','goods','props','tabletop','games') for n in sys.modules[m].JOBS]
    with get_context('fork').Pool(4) as p: r=p.map(one,jobs,8)
    bad=[x for x in r if sum(x[4])>1]; print(len(r),'drawings,',len(bad),'touch an edge'); [print(f'{m}.{n} {w}x{h} top {e[0]} bottom {e[1]} left {e[2]} right {e[3]}') for m,n,w,h,e in bad]
