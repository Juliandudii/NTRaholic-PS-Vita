import sys,os,UnityPy
G=sys.argv[1]
for lv in sys.argv[2:]:
    e=UnityPy.load(os.path.join(G,lv)); f=[x for x in e.files.values() if hasattr(x,'objects')][0]
    for o in f.objects.values():
        if o.type.name=='Camera':
            d=o.read_typetree(); g=f.objects[d['m_GameObject']['m_PathID']].read_typetree(); print(lv,g['m_Name'],'active',g['m_IsActive'],'clear',d['m_ClearFlags'],'rect',d['m_NormalizedViewPortRect'],'size',round(d['orthographic size'],3),'depth',d['m_Depth'],'mask',bin(d['m_CullingMask']['m_Bits']),'target',d['m_TargetTexture']['m_PathID'])
