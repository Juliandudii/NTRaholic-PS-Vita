import sys,os,UnityPy
G=sys.argv[1]
for f in ['resources.assets','sharedassets0.assets','sharedassets2.assets','sharedassets7.assets']:
    env=UnityPy.load(os.path.join(G,f))
    for o in env.objects:
        if o.type.name=='Material':
            m=o.read(); fl=dict(m.m_SavedProperties.m_Floats)
            if '_GradientScale' in fl:
                print(f,o.path_id,m.m_Name,{k[1:]:round(fl[k],3) for k in ('_GradientScale','_FaceDilate','_OutlineWidth','_OutlineSoftness','_ScaleRatioA','_ScaleRatioB','_ScaleRatioC','_UnderlayOffsetX','_UnderlayOffsetY','_UnderlayDilate','_UnderlaySoftness','_GlowPower','_GlowOuter','_WeightNormal','_WeightBold','_Sharpness','_TextureHeight') if k in fl},m.m_ShaderKeywords,{k:(round(v.r,2),round(v.g,2),round(v.b,2),round(v.a,2)) for k,v in m.m_SavedProperties.m_Colors if k in('_OutlineColor','_UnderlayColor','_FaceColor','_GlowColor')})
