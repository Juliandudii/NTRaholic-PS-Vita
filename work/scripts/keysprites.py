import UnityPy, sys, os
G=sys.argv[1]
ids={815,452,2034,687,2748,3243,1029,2918,825,3182,598,1857,115,238,419,2712,2478,1717,3181,457,2324,1807}
env=UnityPy.load(os.path.join(G,'resources.assets'))
f=next(iter(env.files.values())); 
for o in f.objects.values():
    if o.type.name=='Sprite':
        d=o.read(); t=d.m_RD.texture.m_PathID
        if d.m_RD.texture.m_FileID==0 and t in ids:
            r=d.m_Rect; tr=d.m_RD.textureRect; v=d.m_RD.m_VertexData
            print(t,d.m_Name,'sprite',o.path_id,'rect',(r.x,r.y,r.width,r.height),'texrect',(round(tr.x,1),round(tr.y,1),round(tr.width,1),round(tr.height,1)),'verts',v.m_VertexCount,'pivot',(d.m_Pivot.x,d.m_Pivot.y),'ppu',d.m_PixelsToUnits,'border',(d.m_Border.x,d.m_Border.y,d.m_Border.z,d.m_Border.w),'settings',d.m_RD.settingsRaw)
