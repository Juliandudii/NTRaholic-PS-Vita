import sys,os,collections,struct,UnityPy
G=sys.argv[1]; files=['level%d'%i for i in range(8)]+['resources.assets']
env=UnityPy.load(*[os.path.join(G,f) for f in files],*[os.path.join(G,'sharedassets%d.assets'%i) for i in range(8)],os.path.join(G,'globalgamemanagers.assets'))
res=collections.Counter(); ex=collections.defaultdict(list)
for name,sf in env.files.items():
    if os.path.basename(name) not in files: continue
    scripts={}
    def cls(o):
        d=o.get_raw_data(); f,p=struct.unpack_from('<iq',d,16); k=(f,p)
        if k not in scripts:
            try: scripts[k]=o.read(check_read=False).m_Script.read().m_ClassName
            except Exception: scripts[k]=None
        return scripts[k]
    draw={}; mr={}; mocs={}; tr={}; gotr={}; models={}
    for o in sf.objects.values():
        t=o.type.name
        if t=='MonoBehaviour':
            c=cls(o)
            if c=='CubismDrawable': d=o.get_raw_data(); g=struct.unpack_from('<q',d,4)[0]; draw[g]=struct.unpack_from('<i',d,32)[0]
            elif c=='CubismModel': d=o.get_raw_data(); g=struct.unpack_from('<q',d,4)[0]; models[g]=(sf,struct.unpack_from('<iq',d,32))
        elif t=='MeshRenderer': d=o.read(); mr[d.m_GameObject.path_id]=d.m_Materials[0] if d.m_Materials else None
        elif t in('Transform','RectTransform'): d=o.read(); tr[o.path_id]=(d.m_GameObject.path_id,d.m_Father.path_id); gotr[d.m_GameObject.path_id]=o.path_id
    mname={}
    def matname(p):
        k=(p.file_id,p.path_id)
        if k not in mname:
            try: m=p.read(); mname[k]=m.m_Name+' ['+m.m_Shader.read().m_ParsedForm.m_Name+']'
            except Exception as e: mname[k]='?'
        return mname[k]
    con={}
    for g,i in draw.items():
        t=gotr[g]; r=t
        while tr[r][1] and tr[r][0] not in models: r=tr[r][1]
        m=models.get(tr[r][0])
        if not m: res['no model']+=1; continue
        if not m[1][1]: res['model without moc']+=1; continue
        if m[1] not in con:
            from UnityPy.classes import PPtr
            o=None; f,p=m[1]
            asf=sf if f==0 else env.files.get([k for k in env.files if os.path.basename(k).lower()==os.path.basename(sf.externals[f-1].path).lower()][0])
            raw=asf.objects[p].get_raw_data(); n=struct.unpack_from('<i',raw,28)[0]; q=28+4+(n+3)//4*4; b=raw[q+4:]; b=raw[raw.index(b'MOC3'):]
            off=struct.unpack_from('<160I',b,64); con[m[1]]=(b,off)
        b,off=con[m[1]]; fl=b[off[42]+i]  # constant flags of the parts
        k=(fl&15,matname(mr[g]) if mr.get(g) else None); res[k]+=1; ex[k].append((os.path.basename(name),g,i))
for k,v in sorted(res.items(),key=lambda x:-x[1]): print(v,k,ex[k][:2] if k in ex else '')
