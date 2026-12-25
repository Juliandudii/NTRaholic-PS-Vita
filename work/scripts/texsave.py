import UnityPy,sys,os
G,out=sys.argv[1:3]; ids=set(map(int,sys.argv[3:])); os.makedirs(out,exist_ok=True)
for o in UnityPy.load(os.path.join(G,'resources.assets')).objects:
    if o.type.name=='Texture2D' and o.path_id in ids: d=o.read(); d.image.convert('RGBA').save('%s/%d_%s.png'%(out,o.path_id,d.m_Name)); print(o.path_id,d.m_Name,d.m_Width,d.m_Height,d.m_TextureSettings.m_FilterMode)
