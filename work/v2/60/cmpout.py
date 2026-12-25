import sys, struct, time, os
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import numpy as np, outlines
from concurrent.futures import ProcessPoolExecutor
sys.argv=['x']
import convert
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
b=open('/tmp/claude-0/s/686048721286/scratchpad/v2/60/widen.bin','rb').read(); R=[]; p=0
while p<len(b):
    nm=b[p:p+40].split(b'\0')[0].decode(); pid,n,k=struct.unpack_from('<qif',b,p+40); p+=56; pos=np.frombuffer(b,np.float32,2*n,p).reshape(n,2); p+=8*n; R.append((nm,pid,k,pos))
A={}
def one(i):
    nm,pid,k,pos=R[i]; a=A.get(nm) or A.setdefault(nm,convert.Asset(os.path.join(G,nm))); s=outlines.Sprite(a.read(pid)); t0=time.time(); new=outlines.widen(s,k); dt=time.time()-t0
    if new is None: new=s.pos
    if len(new)!=len(pos): return i,9e9,dt,0,0
    e=np.abs(new-pos)*np.abs(s.uv[[0,2]]); m=np.abs(new-s.pos)*np.abs(s.uv[[0,2]]); return i,float(e.max()) if len(e) else 0.,dt,int((e.max(1)>.01).sum()),float(m.max())
if __name__=='__main__':
    t=time.time(); bad=[]; T=0; mx=0; moved=0
    with ProcessPoolExecutor(4) as ex:
        for i,e,dt,c,m in ex.map(one,range(len(R)),chunksize=16):
            T+=dt; mx=max(mx,dt); moved+=m>0
            if e>.01: bad.append((e,c,len(R[i][3]),R[i][0],R[i][1]))
    bad.sort(reverse=True); print(len(R),'sprites,',moved,'widened,',len(bad),'differ by more than 0.01 pixels; %.1f s of work, slowest %.2f s, %.1f s'%(T,mx,time.time()-t)); print(bad[:12])
