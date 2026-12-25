# gridfind.py <game data> <out>: which pictures are pixel art that was blown up by a whole number (all steps lie on a grid)
import sys, time
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import numpy as np, convert as c
from concurrent.futures import ProcessPoolExecutor
def axis(px, ax):
    a=px.astype(np.int16); d=np.abs(np.diff(a,axis=ax)).max(2); d=np.where(d>20,1,0).sum(1-ax); return d
def look(job):
    data,file,pid=job; name=c.FILES[file]
    try: w,h,_,px=c.pixels(data,name,pid)
    except Exception as e: return (name,pid,'error '+str(e)[:60])
    if px is None or isinstance(px,bytes) or w*h>4300000: return None
    h,w=px.shape[:2]
    if min(w,h)<24: return None
    p=np.where(px[:,:,3:4]>8,px,0); best=None
    dx,dy=axis(p,1),axis(p,0)
    if dx.sum()<200 or dy.sum()<200: return None
    for n in (2,3,4,5,6,7,8,9,10,12,16):
        r=[]
        for d in (dx,dy):
            i=(np.arange(len(d))+1)%n; s=np.bincount(i,weights=d,minlength=n); r.append((s.max()/s.sum(),int(s.argmax())))
        if r[0][0]>.93 and r[1][0]>.93: best=(n,round(r[0][0],3),round(r[1][0],3),r[0][1],r[1][1])
    return (name,pid,w,h)+best if best else None
if __name__=='__main__':
    data,out=sys.argv[1:3]; t0=time.time(); jobs=sorted({(data,k[0],k[1]) for k in c.sizes() if k[0]>=0})
    with ProcessPoolExecutor(4) as pool: r=[x for x in pool.map(look,jobs,chunksize=8) if x]
    with open(out,'w') as f:
        for x in r: f.write('\t'.join(map(str,x))+'\n')
    print(len(jobs),'pictures',len(r),'found, %.0f s'%(time.time()-t0))
