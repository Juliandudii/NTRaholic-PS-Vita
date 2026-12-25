import sys,os,collections,struct,UnityPy
G=sys.argv[1]; files=['level%d'%i for i in range(8)]+['resources.assets']
env=UnityPy.load(*[os.path.join(G,f) for f in files],os.path.join(G,'globalgamemanagers.assets'))
c=collections.Counter(); ex=collections.defaultdict(list)
for name,sf in env.files.items():
    n=os.path.basename(name)
    if n not in files: continue
    scripts={}
    def cls(o):
        d=o.get_raw_data(); k=struct.unpack_from('<iq',d,16)
        if k not in scripts:
            try: scripts[k]=o.read(check_read=False).m_Script.read().m_ClassName
            except Exception: scripts[k]=None
        return scripts[k]
    go={}; dr={}; cr={}; mr={}; models=set(); part={}; tr={}; g2t={}
    for o in sf.objects.values():
        t=o.type.name
        if t=='GameObject': d=o.read(); go[o.path_id]=(d.m_Name,d.m_IsActive)
        elif t in('Transform','RectTransform'): d=o.read(); tr[o.path_id]=(d.m_GameObject.path_id,d.m_Father.path_id,(d.m_LocalPosition.x,d.m_LocalPosition.y,d.m_LocalPosition.z),(d.m_LocalScale.x,d.m_LocalScale.y)); g2t[d.m_GameObject.path_id]=o.path_id
        elif t=='MeshRenderer': d=o.read(); mr[d.m_GameObject.path_id]=d.m_Enabled
        elif t=='MonoBehaviour':
            k=cls(o); d=o.get_raw_data(); g=struct.unpack_from('<q',d,4)[0]
            if k=='CubismDrawable': dr[g]=struct.unpack_from('<i',d,32)[0]
            elif k=='CubismRenderer': cr[g]=(d[12],d[32:])
            elif k=='CubismModel': models.add(g)
            elif k=='CubismPart': part[g]=1
    def root(g):
        t=g2t[g]; path=[go[g][0]]; off=False
        while tr[t][1]:
            t=tr[t][1]; path.append(go[tr[t][0]][0])
            if tr[t][0] in models: return '/'.join(path[-1:]),off
            off|=not go[tr[t][0]][1]
        return '?',off
    for g,i in dr.items():
        m,poff=root(g); act=go[g][1]; c[(n,'drawable go active',act)]+=1; c[(n,'renderer enabled',mr.get(g))]+=1; c[(n,'cubismrenderer enabled',cr.get(g,(None,))[0])]+=1; c[(n,'parent off',poff)]+=1
        t=tr[g2t[g]]
        if t[2][0] or t[2][1] or t[3]!=(1,1): c[(n,'moved/scaled part')]+=1; ex['moved'].append((n,m,go[g][0],i,t[2],t[3]))
        if not act or mr.get(g)==False or cr.get(g,(1,))[0]==0 or poff: ex['off'].append((n,m,go[g][0],i,act,mr.get(g),cr.get(g,(None,))[0],poff))
    for g in part:
        if not go[g][1]: c[(n,'part go off')]+=1
for k,v in sorted(c.items(),key=str): print(v,k)
print(len(ex['off'])); [print(x) for x in ex['off'][:60]]; print('moved',len(ex['moved'])); [print(x) for x in ex['moved'][:20]]
