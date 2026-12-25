# complete4.py <least block>: the pictures with the largest differences once more: is it only that edges lie a point aside? Every point is compared with the 3 x 3 points around it on the other side. Numbers only
import sys,glob,re
src=open('/tmp/claude-0/s/686048721286/scratchpad/scripts69/complete2.py').read(); head=src[:src.index('o=open(out')]; least=float(sys.argv[1]); sys.argv=[sys.argv[0],'0','1','999','/dev/null']; exec(head.replace("done={tuple","done={tuple"))
R=[l.rstrip('\n').split('\t') for p in sorted(glob.glob(S+'/v2/70/pic/p*.tsv')) for l in open(p)]; R=[r for r in R if len(r)>=12 and float(r[7])>=least]; print(len(R),'pictures with a block of at least',least)
envs={}; res=[]
for r in sorted(R,key=lambda r:-float(r[7])):
    fi,pid=int(r[0]),int(r[1]); name=convert.FILES[fi]
    if name not in envs:
        e=UnityPy.load(os.path.join(G,name)); envs[name]={q.path_id:q for q in e.objects}
        for q in os.listdir(G):
            if q.endswith('.resS') and q.startswith(name): e.load_file(os.path.join(G,q))
    px=np.asarray(envs[name][pid].read().image.convert('RGBA'))[::-1]; H,W=px.shape[:2]; worst=(0,)
    for own,number,flags,x,y,cw,ch in owners.get((fi,pid),[(name,pid,0,0,0,0,0)]):
        es=rows.get((W,H,x,y,cw or W,ch or H,zlib.crc32(own.lower().encode()),number)); e=max(es); s=stored(e).astype(np.float32); vw,vh=e[1],e[2]; c=(px[y:y+ch,x:x+cw] if cw else px).astype(np.float32); h0,w0=c.shape[:2]; al=c[...,3:]/255; c=np.dstack([c[...,:3]*al,c[...,3]]) if not flags&1 else c
        tw,th=min(vw,w0),min(vh,h0); to=lambda q: q if q.shape[:2]==(th,tw) else np.dstack([np.asarray(Image.fromarray(q[...,i],'F').resize((tw,th),Image.BOX)) for i in range(4)]); c,s=to(c),to(s)
        if e[3]==4: c[...,:3]=0; s[...,:3]=0
        g=lambda q: q[...,:3]+(255-q[...,3:])/2 if not flags&1 else q[...,:3]; a,b=g(c),g(s)
        def near(a,b):
            p=np.pad(b,((1,1),(1,1),(0,0)),'edge'); lo=np.min([p[1+i:1+i+th,1+j:1+j+tw] for i in(-1,0,1) for j in(-1,0,1)],0); hi=np.max([p[1+i:1+i+th,1+j:1+j+tw] for i in(-1,0,1) for j in(-1,0,1)],0); return np.maximum(0,np.maximum(lo-a,a-hi)).mean(2)
        d=np.maximum(near(a,b),near(b,a)); 
        if tw>=8 and th>=8:
            ys=np.linspace(0,th,9).astype(int); xs=np.linspace(0,tw,9).astype(int); m=np.add.reduceat(np.add.reduceat(d,ys[:-1],0),xs[:-1],1)/np.outer(np.diff(ys),np.diff(xs)); worst=max(worst,(float(m.max()),float(d.mean()),number,(x,y,cw,ch),(vw,vh),flags))
        else: worst=max(worst,(float(d.mean()),float(d.mean()),number,(x,y,cw,ch),(vw,vh),flags))
    res.append((worst,r[0],r[1],r[2]+'x'+r[3],r[7]))
res.sort(key=lambda q:-q[0][0]); print('worst block with a tolerance of one point: largest %.1f, %d above 8, %d above 4'%(res[0][0][0],sum(q[0][0]>8 for q in res),sum(q[0][0]>4 for q in res)))
for q in res[:14]: print(q)
