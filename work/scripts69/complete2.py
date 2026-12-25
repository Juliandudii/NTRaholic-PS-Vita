# complete2.py <part> <parts> <seconds> <out.tsv>: every picture of the game against what the pack holds, decoded with UnityPy (not with the converter's own code). Numbers only: no names, no pictures.
# columns: file pid w h | share of the visible pixels that no stored part covers | per picture: worst mean difference of a part, worst block (1/8 of its width and height), its position | stored parts, largest scale
import struct,sys,os,zlib,time,io
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import lz4.block, numpy as np, convert, UnityPy
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); part,parts,limit=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); out=sys.argv[4]; t0=time.time()
f=open(S+'/vnew/textures.pack','rb'); head=f.read(16); n=struct.unpack('<3I',head[4:])[1]; tab=f.read(48*n); rows={}
for i in range(n):
    pid,file,w,h,x,y,cw,ch,vw,vh,fmt,filt,wrap,z,cs,size,off=struct.unpack('<qI8H4BIIQ',tab[i*48:i*48+48]); rows.setdefault((w,h,x,y,cw or w,ch or h,file,pid),[]).append((vw*vh,vw,vh,fmt,cs,size,off))
def stored(e):
    _,w,h,fmt,cs,size,off=e; f.seek(off); d=f.read(cs); d=lz4.block.decompress(d,uncompressed_size=size) if cs!=size else d; d=np.frombuffer(d,np.uint8)
    if fmt==5: return d[:1024].reshape(256,4)[d[1024:].reshape(h,-1)[:, :w]]
    if fmt==6: q=d[64:].reshape(h,-1); return d[:64].reshape(16,4)[np.stack([q&15,q>>4],2).reshape(h,-1)[:, :w]]
    if fmt==4: q=d.reshape(h,-1)[:, :w]; return np.dstack([q]*4)
    return d.reshape(h,w,4)
table=convert.sizes(); done=set()
if os.path.exists(out): done={tuple(l.split('\t')[:2]) for l in open(out)}
owners={}                                                   # which rows of the pack belong to which picture
for (file,pid),ps in table.items():
    for owner,number,rates,flags,x,y,cw,ch in ps: owners.setdefault((file,pid),[]).append((convert.FILES[owner],number,flags,x,y,cw,ch))
o=open(out,'a'); k=0
for fi,name in enumerate(convert.FILES):
    a=convert.Asset(os.path.join(G,name)); pids=[p for p,q in a.objects.items() if q[0]==28]; env=None
    for pid in pids:
        k+=1
        if k%parts!=part or (str(fi),str(pid)) in done: continue
        if time.time()-t0>limit: print('time is up',part); sys.exit(3)
        if env is None:
            env=UnityPy.load(os.path.join(G,name)); objs={q.path_id:q for q in env.objects}
            for r in os.listdir(G):
                if r.endswith('.resS') and r.startswith(name): env.load_file(os.path.join(G,r))
        try: im=objs[pid].read().image
        except Exception as e: o.write(f'{fi}\t{pid}\t0\t0\tcannot be read\n'); continue
        im=im.convert('RGBA'); W,H=im.size; px=np.asarray(im)[::-1]; cover=np.zeros((H,W),bool); worst=0; block=(0,0,0); best=0; missing=0; cnt=0
        for own,number,flags,x,y,cw,ch in owners.get((fi,pid),[(name,pid,0,0,0,0,0)]):
            es=rows.get((W,H,x,y,cw or W,ch or H,zlib.crc32(own.lower().encode()),number))
            if not es: missing+=1; continue
            cnt+=1; e=max(es); s=stored(e).astype(np.float32); vw,vh=e[1],e[2]; c=(px[y:y+ch,x:x+cw] if cw else px); cover[y:y+(ch or H),x:x+(cw or W)]=True; h0,w0=c.shape[:2]; best=max(best,vw/w0)
            c=c.astype(np.float32); al=c[...,3:]/255; c=np.dstack([c[...,:3]*al,c[...,3]]) if not flags&1 else c                       # as the pack stores it: colours times how solid they are
            tw,th=min(vw,w0),min(vh,h0)
            def to(q): return q if q.shape[:2]==(th,tw) else np.dstack([np.asarray(Image.fromarray(q[...,i],'F').resize((tw,th),Image.BOX)) for i in range(4)])
            c,s=to(c),to(s)
            if e[3]==4: c[...,:3]=0; s[...,:3]=0                                   # letters and other pictures of which only the solidity is stored
            d=np.abs((c[...,:3]+(255-c[...,3:])/2)-(s[...,:3]+(255-s[...,3:])/2)).mean(2) if not flags&1 else np.abs(c[...,:3]-s[...,:3]).mean(2); m=float(d.mean()); worst=max(worst,m)
            if tw>=8 and th>=8:
                ys=np.linspace(0,th,9).astype(int); xs=np.linspace(0,tw,9).astype(int); g=np.add.reduceat(np.add.reduceat(d,ys[:-1],0),xs[:-1],1)/np.outer(np.diff(ys),np.diff(xs)); j=np.unravel_index(g.argmax(),g.shape); b=float(g[j])
                if b>block[0]: block=(b,int(j[1]),int(j[0]))
        vis=px[...,3]>2; tot=int(vis.sum()); un=int((vis&~cover).sum()); o.write(f'{fi}\t{pid}\t{W}\t{H}\t{un/max(tot,1):.4f}\t{un}\t{worst:.2f}\t{block[0]:.1f}\t{block[1]},{block[2]}\t{cnt}\t{missing}\t{best:.3f}\n'); o.flush()
print('part',part,'complete',round(time.time()-t0),'s')
