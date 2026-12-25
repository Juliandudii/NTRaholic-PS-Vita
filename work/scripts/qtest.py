# error of the old compression and of palettes on pictures of all kinds (numbers only)
import sys,time,json,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import getpic as g, pictures as P, etcpak, texture2ddecoder as t2d
from concurrent.futures import ProcessPoolExecutor
def blur(a): a=a.astype(np.float32); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
def one(j):
    f,pid,s=j; p=P.premultiply(g.get(f,pid)); h,w=p.shape[:2]; t=time.time(); q=P.scale(p,max(4,int(w*s)//4*4),max(4,int(h*s)//4*4)); t1=time.time()-t; H,W=q.shape[:2]
    t=time.time(); pal,ix,e=P.quantise(q); t2=time.time()-t; a=pal[ix]; d=etcpak.compress_bc3(np.ascontiguousarray(q).tobytes(),W,H); b=np.frombuffer(t2d.decode_bc3(d,W,H),np.uint8).reshape(H,W,4)[:,:,[2,1,0,3]]
    vis=blur(q)[:,:,3]>4; er=lambda x: float(np.sqrt(((blur(x)-blur(q))**2).sum(2)[vis].mean())); mx=lambda x: float(np.percentile(np.sqrt(((blur(x)-blur(q))**2).sum(2)[vis]),99.5))
    import lz4.block as z; return (f[:12],pid,W,H,len(np.unique(q.reshape(-1,4).view(np.uint32))),round(er(a),2),round(mx(a),1),round(er(b),2),round(mx(b),1),len(z.compress(ix.tobytes(),mode='high_compression',compression=9))//1000,len(z.compress(d,mode='high_compression',compression=9))//1000,round(t1,2),round(t2,2))
if __name__=='__main__':
    import densum as D; big=[t for k,t in D.names.items() if t['w']*t['h']>=300*300 and t['w']<=4096 and t['fmt']!='Alpha8']; import random; random.seed(5); J=[(t['file'],t['pid'],.55) for t in random.sample(big,40)]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,J))
    print('file pid w h colours | palette rms, 99.5% | old rms, 99.5% | kB kB | s s')
    for r in sorted(R,key=lambda r:-r[5]): print(*r)
    a=np.array([[r[5],r[6],r[7],r[8],r[9],r[10]] for r in R]); print('mean',a.mean(0).round(2))
