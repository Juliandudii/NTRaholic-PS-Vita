import sys,os,UnityPy,collections
G=sys.argv[1]; names=['level%d'%i for i in range(8)]+['sharedassets%d.assets'%i for i in range(8)]+['resources.assets']
env=UnityPy.load(*[os.path.join(G,n) for n in names if os.path.exists(os.path.join(G,n))],os.path.join(G,'globalgamemanagers.assets')); c=collections.Counter(); ex={}
for name,sf in env.files.items():
    n=os.path.basename(name)
    for o in sf.objects.values():
        if o.type.name=='SpriteRenderer':
            x=o.read(); k=(n,x.m_DrawMode,x.m_MaskInteraction); c[k]+=1
            if x.m_DrawMode and k not in ex:
                try: sp=x.m_Sprite.read(); ex[k]=[]; 
                except Exception: continue
            if x.m_DrawMode and len(ex.get(k,[]))<6:
                sp=x.m_Sprite.read() if x.m_Sprite else None; ex.setdefault(k,[]).append((x.m_GameObject.read().m_Name,round(x.m_Size.x,2),round(x.m_Size.y,2),sp and (sp.m_Name,sp.m_Rect.width,sp.m_Rect.height,sp.m_PixelsToUnits,(sp.m_Border.x,sp.m_Border.y,sp.m_Border.z,sp.m_Border.w)),x.m_SpriteTileMode,x.m_WasSpriteAssigned))
for k,v in sorted(c.items()): print(k,v)
for k,v in ex.items(): print(k); [print('   ',q) for q in v]
