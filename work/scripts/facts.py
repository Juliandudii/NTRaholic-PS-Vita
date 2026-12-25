import sys,os,UnityPy
G=sys.argv[1]
env=UnityPy.load(os.path.join(G,'globalgamemanagers')); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
for o in sf.objects.values():
    if o.type.name=='PlayerSettings':
        try:
            t=o.read_typetree(); print({k:v for k,v in t.items() if 'olorSpace' in k or 'defaultScreen' in k or 'ullscreen' in k})
        except Exception as e: print('ps',e)
env=UnityPy.load(os.path.join(G,'resources.assets')); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
for p in (5212,5213,5214,5215):
    t=sf.objects[p].read_typetree(); print(p,t['m_Name'],t['m_Width'],t['m_Height'],t.get('m_ColorFormat'),t.get('m_AntiAliasing'),t.get('m_DepthFormat'))
