import sys,os,UnityPy,collections
G=sys.argv[1]; names=['level%d'%i for i in range(8)]+['sharedassets%d.assets'%i for i in range(8)]+['resources.assets']
c=collections.Counter()
for n in names:
    p=os.path.join(G,n)
    if not os.path.exists(p): continue
    env=UnityPy.load(p)
    for o in env.objects:
        if o.type.name=='Sprite':
            s=o.read(); d=s.m_RD.m_VertexData; ch=d.m_Channels; uv=ch[4] if len(ch)>4 else None; t=s.m_RD.uvTransform; key=(n,'uv chan dim %d'%(uv.dimension if uv else -1),'transform zero' if t.x==0 and t.y==0 and t.z==0 and t.w==0 else 'transform set', s.m_RD.settingsRaw & 1, 'pack mode %d'%((s.m_RD.settingsRaw>>1)&1),'rot %d'%((s.m_RD.settingsRaw>>2)&15),'mesh %d'%((s.m_RD.settingsRaw>>6)&1)); c[key]+=1
            if s.m_Name in('bg_night','Jump') and n=='resources.assets': print(s.m_Name,vars(t) if hasattr(t,'__dict__') else t,s.m_PixelsToUnits,s.m_Rect.x,s.m_Rect.width,d.m_VertexCount,[(q.stream,q.offset,q.format,q.dimension) for q in ch[:6]],s.m_RD.textureRect.x,s.m_RD.textureRect.width,len(d.m_DataSize))
for k,v in sorted(c.items()): print(v,k)
