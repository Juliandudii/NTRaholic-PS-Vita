import numpy as np,sys
def rd(f): a=np.fromfile(f,np.uint8); return a[:len(a)//6120*6120].reshape(-1,34,60,3).astype(int)
a,b=rd(sys.argv[1]),rd(sys.argv[2]); n=min(len(a),len(b)); d=abs(a[:n]-b[:n]).max(-1)
for i in range(n):
    m=d[i]>28
    if m.any(): y,x=np.where(m); print(i,int(m.sum()),'x',x.min(),x.max(),'y',y.min(),y.max(),'max',int(d[i].max()))
