# colours.py: how many colours the pictures of the walkable places have, and how much of the picture the most frequent ones cover
import sys, os, collections; sys.path[:0]=['/tmp/claude-0/s/686048721286/scratchpad/scripts','/home/user/ntraholic-vita-port/converter']
import getpic, numpy as np, zlib
from concurrent.futures import ProcessPoolExecutor
S='/tmp/claude-0/s/686048721286/scratchpad/'
F=["globalgamemanagers","globalgamemanagers.assets","resources.assets"]+[f"level{i}" for i in range(8)]+[f"sharedassets{i}.assets" for i in range(8)]
crc={zlib.crc32(n.encode()):n for n in F}
def one(k):
    try: p=getpic.get(k[0],k[1])
    except Exception as e: return k,None
    h,w=p.shape[:2]; v=p.reshape(-1,4).astype(np.uint32); v=v[v[:,3]>0]
    if not len(v): return k,(w,h,0,0,0,0)
    key=v[:,0]|v[:,1]<<8|v[:,2]<<16|v[:,3]<<24; u,c=np.unique(key,return_counts=True); c=np.sort(c)[::-1]
    solid=(v[:,3]==255).mean(); return k,(w,h,len(u),c[:16].sum()/c.sum(),c[:48].sum()/c.sum(),solid)
if __name__=='__main__':
    pics=collections.defaultdict(set)
    for s in (1,2,3,7):
        for l in open(S+'v2/measure/scenes/stat%d.tsv'%s):
            c=l.split('\t')
            if c[0]!='sprite' and int(c[0]) in crc: pics[crc[int(c[0])],int(c[1])].add(s)
    ks=sorted(pics); print(len(ks))
    with ProcessPoolExecutor(4) as ex, open(S+'v2/61/colours.tsv','w') as o:
        for k,r in ex.map(one,ks,chunksize=8):
            if r: o.write('\t'.join(map(str,(k[0],k[1],','.join(map(str,sorted(pics[k]))))+tuple(r)))+'\n')
