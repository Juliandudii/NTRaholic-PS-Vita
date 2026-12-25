# writes per model: moc file, parameter values, part opacities, renderer enabled flags; and dumps the moc files
import sys,os,struct,UnityPy
G,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True); files=['level0','level2','level7']
env=UnityPy.load(*[os.path.join(G,f) for f in files],os.path.join(G,'resources.assets'),os.path.join(G,'globalgamemanagers.assets'),*[os.path.join(G,'sharedassets%d.assets'%i) for i in (0,2,7)])
lst=open(out+'/list.txt','w'); done=set()
for name,sf in env.files.items():
    n=os.path.basename(name)
    if n not in files: continue
    sc={}
    def cls(o):
        k=struct.unpack_from('<iq',o.get_raw_data(),16)
        if k not in sc:
            try: sc[k]=o.read(check_read=False).m_Script.read().m_ClassName
            except Exception: sc[k]=None
        return sc[k]
    tr={}; g2t={}; mr={}; dr={}; pa={}; pt={}; models={}
    for o in sf.objects.values():
        t=o.type.name
        if t in('Transform','RectTransform'): d=o.read(); tr[o.path_id]=(d.m_GameObject.path_id,d.m_Father.path_id); g2t[d.m_GameObject.path_id]=o.path_id
        elif t=='MeshRenderer': d=o.read(); mr[d.m_GameObject.path_id]=int(d.m_Enabled)
        elif t=='MonoBehaviour':
            c=cls(o); d=o.get_raw_data(); g=struct.unpack_from('<q',d,4)[0]
            if c=='CubismDrawable': dr[g]=struct.unpack_from('<i',d,32)[0]
            elif c=='CubismParameter': pa[g]=struct.unpack_from('<if',d,32)
            elif c=='CubismPart': pt[g]=struct.unpack_from('<if',d,32)
            elif c=='CubismModel': models[g]=(o.path_id,struct.unpack_from('<iq',d,32))
    def root(g):
        t=g2t[g]
        while tr[t][1]:
            t=tr[t][1]
            if tr[t][0] in models: return tr[t][0]
    R={g:[[],[],[]] for g in models}
    for g,v in dr.items():
        r=root(g)
        if r: R[r][2].append((v,mr.get(g,0)))
    for g,v in pa.items():
        r=root(g)
        if r: R[r][0].append(v)
    for g,v in pt.items():
        r=root(g)
        if r: R[r][1].append(v)
    for g,(pid,(f,p)) in models.items():
        if not p: continue
        ext=sf.externals[f-1].path if f else n; asf=[x for k,x in env.files.items() if os.path.basename(k).lower()==os.path.basename(ext).lower()][0]; fn='%s_%d.moc3'%(os.path.basename(ext).split('.')[0],p)
        if fn not in done: raw=asf.objects[p].get_raw_data(); open(out+'/'+fn,'wb').write(raw[raw.index(b'MOC3'):]); done.add(fn)
        a,b,c=R[g]; lst.write('%s %d %s %d %d %d\n'%(n,pid,fn,len(a),len(b),len(c))); [lst.write('%d %r '%x) for x in a]; lst.write('\n'); [lst.write('%d %r '%x) for x in b]; lst.write('\n'); [lst.write('%d %d '%x) for x in c]; lst.write('\n')
