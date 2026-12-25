import sys,glob
src=open('/tmp/claude-0/s/686048721286/scratchpad/scripts69/complete5.py').read(); want=[tuple(map(int,a.split(':'))) for a in sys.argv[1:]]; sys.argv=['x','0','1','999','/dev/null']; exec(src[:src.index("for fi,name in enumerate(convert.FILES):")])
envs={}
for fi,pid in want:
    name=convert.FILES[fi]
    if name not in envs:
        env=UnityPy.load(os.path.join(G,name)); envs[name]={q.path_id:q for q in env.objects}
        for r in os.listdir(G):
            if r.endswith('.resS') and r.startswith(name): env.load_file(os.path.join(G,r))
    px=np.asarray(envs[name][pid].read().image.convert('RGBA'))[::-1]; H,W=px.shape[:2]
    for own,number,flags,x,y,cw,ch in owners.get((fi,pid),[(name,pid,0,0,0,0,0)]):
        e=max(rows[(W,H,x,y,cw or W,ch or H,zlib.crc32(own.lower().encode()),number)]); s=stored(e).astype(np.float32); c=(px[y:y+ch,x:x+cw] if cw else px).astype(np.float32); al=c[...,3:]/255
        if not flags&1: c=np.dstack([c[...,:3]*al,c[...,3]])
        th,tw=min(e[2],c.shape[0]),min(e[1],c.shape[1]); to=lambda q: q if q.shape[:2]==(th,tw) else np.dstack([np.asarray(Image.fromarray(q[...,i],'F').resize((tw,th),Image.BOX)) for i in range(4)]); c,s=to(c),to(s)
        a,b=steps(c),steps(s); p,q=blocks(a,th,tw),blocks(b,th,tw); r=np.where(p>max(6,.35*p.mean()),q/np.maximum(p,1e-6),9); j,i=np.unravel_index(r.argmin(),r.shape); ys=np.linspace(0,th,9).astype(int); xs=np.linspace(0,tw,9).astype(int); u=a[ys[j]:ys[j+1],xs[i]:xs[i+1]]; v=b[ys[j]:ys[j+1],xs[i]:xs[i+1]]
        print(fi,pid,'part',number,(x,y,cw,ch),'stored',e[1:4],'flags',flags,'| poorest block',(int(j),int(i)),'steps per point %.1f -> %.1f'%(p[j,i],q[j,i]),'| points with a clear step (>40): %.3f -> %.3f'%((u>40).mean(),(v>40).mean()),'| faint ones (2..16): %.2f -> %.2f'%(((u>=2)&(u<=16)).mean(),((v>=2)&(v<=16)).mean()),'| whole %.1f -> %.1f'%(p.mean(),q.mean()))
