import sys
src=open('/tmp/claude-0/s/686048721286/scratchpad/scripts69/complete2.py').read(); want=[(int(a.split(':')[0]),int(a.split(':')[1]),int(a.split(':')[2]) if a.count(':')>1 else None) for a in sys.argv[1:]]; sys.argv=['x','0','1','999','/dev/null']; exec(src[:src.index("o=open(out,'a')")])
np.set_printoptions(linewidth=200,precision=1,suppress=True)
for fi,pid,only in want:
    name=convert.FILES[fi]; env=UnityPy.load(os.path.join(G,name)); objs={q.path_id:q for q in env.objects}
    for r in os.listdir(G):
        if r.endswith('.resS') and r.startswith(name): env.load_file(os.path.join(G,r))
    px=np.asarray(objs[pid].read().image.convert('RGBA'))[::-1]; H,W=px.shape[:2]
    for own,number,flags,x,y,cw,ch in owners.get((fi,pid),[(name,pid,0,0,0,0,0)]):
        if only is not None and number!=only: continue
        es=rows[(W,H,x,y,cw or W,ch or H,zlib.crc32(own.lower().encode()),number)]; e=max(es); s=stored(e).astype(np.float32); c=(px[y:y+ch,x:x+cw] if cw else px).astype(np.float32); al=c[...,3:]/255
        if not flags&1: c=np.dstack([c[...,:3]*al,c[...,3]])
        th,tw=min(e[2],c.shape[0]),min(e[1],c.shape[1]); to=lambda q: q if q.shape[:2]==(th,tw) else np.dstack([np.asarray(Image.fromarray(q[...,i],'F').resize((tw,th),Image.BOX)) for i in range(4)]); c,s=to(c),to(s)
        ys=np.linspace(0,th,9).astype(int); xs=np.linspace(0,tw,9).astype(int); d=np.array([[np.abs(c[ys[j]:ys[j+1],xs[i]:xs[i+1]].mean((0,1))-s[ys[j]:ys[j+1],xs[i]:xs[i+1]].mean((0,1))).max() for i in range(8)] for j in range(8)]); j,i=np.unravel_index(d.argmax(),d.shape); q=c[ys[j]:ys[j+1],xs[i]:xs[i+1]]; w=s[ys[j]:ys[j+1],xs[i]:xs[i+1]]; print('picture',fi,pid,'part',number,(x,y,cw,ch),'stored',[(z[1],z[2],z[3]) for z in es],'flags',flags); print(' worst block',j,i,'original',q.mean((0,1)),'stored',w.mean((0,1)),'| solid in the original',float((q[...,3]>250).mean()),'stored',float((w[...,3]>250).mean()),'| spread',q.std((0,1)),w.std((0,1))); print(d)
