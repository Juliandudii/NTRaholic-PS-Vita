# complete5.py <part> <parts> <seconds> <out.tsv>: was anything blacked out, painted over, blurred or made coarse? For every stored part, in 8 x 8 blocks: difference of the mean colours, and how much detail (sum of the steps between neighbours) is left compared with the original at the same size
import sys,os
src=open('/tmp/claude-0/s/686048721286/scratchpad/scripts69/complete2.py').read(); exec(src[:src.index("o=open(out,'a')")])
o=open(out,'a'); k=0
def blocks(q,th,tw): ys=np.linspace(0,th,9).astype(int); xs=np.linspace(0,tw,9).astype(int); a=np.add.reduceat(np.add.reduceat(q,ys[:-1],0),xs[:-1],1); s=np.outer(np.diff(ys),np.diff(xs)); return a/(s if q.ndim==2 else s[...,None])
def steps(q): g=q[...,:3].sum(2)+q[...,3]; d=np.zeros(g.shape,np.float32); d[:,:-1]+=np.abs(np.diff(g,axis=1)); d[:-1]+=np.abs(np.diff(g,axis=0)); return d
for fi,name in enumerate(convert.FILES):
    a=convert.Asset(os.path.join(G,name)); pids=[p for p,q in a.objects.items() if q[0]==28]; objs=None
    for pid in pids:
        k+=1
        if k%parts!=part or (str(fi),str(pid)) in done: continue
        if time.time()-t0>limit: print('time is up',part); sys.exit(3)
        if objs is None:
            env=UnityPy.load(os.path.join(G,name)); objs={q.path_id:q for q in env.objects}
            for r in os.listdir(G):
                if r.endswith('.resS') and r.startswith(name): env.load_file(os.path.join(G,r))
        try: im=objs[pid].read().image.convert('RGBA')
        except Exception: o.write(f'{fi}\t{pid}\tnot readable\n'); continue
        W,H=im.size; px=np.asarray(im)[::-1]; mc=(0,0,0); least=(9,0,0); al_=1.0
        for own,number,flags,x,y,cw,ch in owners.get((fi,pid),[(name,pid,0,0,0,0,0)]):
            e=max(rows[(W,H,x,y,cw or W,ch or H,zlib.crc32(own.lower().encode()),number)]); s=stored(e).astype(np.float32); vw,vh=e[1],e[2]; c=(px[y:y+ch,x:x+cw] if cw else px).astype(np.float32); h0,w0=c.shape[:2]; al=c[...,3:]/255
            if not flags&1: c=np.dstack([c[...,:3]*al,c[...,3]])
            tw,th=min(vw,w0),min(vh,h0); to=lambda q: q if q.shape[:2]==(th,tw) else np.dstack([np.asarray(Image.fromarray(q[...,i],'F').resize((tw,th),Image.BOX)) for i in range(4)]); c,s=to(c),to(s)
            if e[3]==4: c[...,:3]=0; s[...,:3]=0
            if tw<16 or th<16: d=float(np.abs(c.mean((0,1))-s.mean((0,1))).max()); mc=max(mc,(d,number,0)); continue
            d=np.abs(blocks(c,th,tw)-blocks(s,th,tw)).max(2); mc=max(mc,(float(d.max()),number,int(d.argmax()))); p,q=blocks(steps(c),th,tw),blocks(steps(s),th,tw); some=p>max(6,.35*p.mean()); r=np.where(some,q/np.maximum(p,1e-6),9); least=min(least,(float(r.min()),number,int(r.argmin()))); al_=min(al_,float(q.sum()/max(p.sum(),1e-6)))
        o.write(f'{fi}\t{pid}\t{W}\t{H}\t{mc[0]:.1f}\t{mc[1]}\t{mc[2]}\t{least[0]:.3f}\t{least[1]}\t{least[2]}\t{al_:.3f}\n'); o.flush()
print('part',part,'complete',round(time.time()-t0),'s')
