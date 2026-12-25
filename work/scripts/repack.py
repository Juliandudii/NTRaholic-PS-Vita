# repack.py <game data> <pack> <new pack> <old table> [changed code: also all that are redrawn]: converts only the pictures whose line in the table changed
import sys, struct, zlib, os, time
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert as c, pictures as pic
from concurrent.futures import ProcessPoolExecutor
def table(p):
    t={}
    for l in open(p):
        v=l.split()
        if l[0]=='T': t.setdefault((int(v[1]),int(v[2])),[]).append((v[1],v[2],tuple(float(x) for x in v[3].split(',')),int(v[4]),*v[5:9]))
        elif l[0]=='S': t.setdefault((int(v[3]),int(v[4])),[]).append((v[1],v[2],tuple(float(x) for x in v[5].split(',')),int(v[10]) if len(v)>10 else 0,*v[6:10]))
    return t
def one(a):
    t=time.time(); r=c.convert(a); return a[1:3],time.time()-t,r
if __name__=='__main__':
    data,pack,out,old=sys.argv[1:5]; more=len(sys.argv)>5; a,b=table(old),table('/home/user/ntraholic-vita-port/converter/pictures.tsv'); ch=sorted(k for k in b if a.get(k)!=b[k] or (more and any(x[3]&4 for x in b[k]))); print(len(ch),'pictures changed',flush=True); new=c.sizes(); t0=time.time(); done=[]; slow=[]
    with ProcessPoolExecutor(4) as pool:
        for i,(k,t,r) in enumerate(pool.map(one,[(data,f,p,new.get((f,p))) for f,p in ch]+[(data,-1,0,None)])):
            done+=r; slow.append((t,k)); 
            if i%200==0: print(i,'%.0f s'%(time.time()-t0),flush=True)
    slow.sort(reverse=True); print('slowest',[(round(t,1),k) for t,k in slow[:8]],'all %.0f s of work'%sum(t for t,_ in slow))
    d=open(pack,'rb').read(); _,ver,n,start=struct.unpack_from('<4sIII',d,0); rows={}; again={(zlib.crc32(x[0].lower().encode()),x[1]) for x in done}
    for i in range(n):
        pid,file,w,h,x,y,cw,chh,vw,vh,kind,sm,wr,only,packed,size,at=struct.unpack_from('<qIHHHHHHHHBBBBIIQ',d,16+48*i)
        if (file,pid) not in again: rows[(file,pid,only&15)]=[(file,pid,only,w,h,x,y,cw,chh,vw,vh,kind,sm,wr,packed,size),d[at:at+packed]]
    kept=sum(len(z) for _,z in rows.values())
    for name,pid,w,h,x,y,cw,chh,vw,vh,kind,sm,wr,sz,z,only in done:
        k=(zlib.crc32(name.lower().encode()),pid,only&15); rows[k]=[(k[0],pid,only,w,h,x,y,cw,chh,vw,vh,kind,sm,wr,len(z),sz),z]
    t=[]; body=[]; at=0
    for k in sorted(rows): r,z=rows[k]; t.append(r+(at,)); body.append(z); at+=len(z)
    pic.write_pack(out,t,body); print(len(t),'pictures',os.path.getsize(out),'bytes (%d kept), %.0f s'%(kept,time.time()-t0))
    import collections; s=collections.Counter(); m=collections.Counter(); r=collections.Counter()
    for q in t: s[q[2]&15]+=q[14]; m[q[2]&15]+=1; r[q[2]&15]+=q[15]
    print('per size:',[(k,m[k],'%.1f MB packed, %.0f MB raw'%(s[k]/1e6,r[k]/1e6)) for k in sorted(m)])
