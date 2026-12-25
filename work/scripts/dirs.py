# all timelines: wrap mode, tracks' targets and whether the target has a controller
import sys,os,UnityPy
G=sys.argv[1]
for l in (range(8) if len(sys.argv)<3 else map(int,sys.argv[2].split(','))):
    env=UnityPy.load(os.path.join(G,'level%d'%l)); ob={}
    sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    for o in env.objects:
        if o.type.name=='PlayableDirector':
            d=o.read(); go=d.m_GameObject.read(); out=[]
            for b in d.m_SceneBindings:
                v=b.value
                if not v or v.path_id==0: continue
                try: x=v.read()
                except Exception as e: out.append('?'); continue
                n=x.m_GameObject.read().m_Name if hasattr(x,'m_GameObject') else getattr(x,'m_Name','?'); ctl=''
                if v.type.name=='Animator': ctl=' ctl' if x.m_Controller and x.m_Controller.path_id else ' no-ctl'
                out.append(v.type.name+':'+n+ctl)
            print('level%d'%l,go.m_Name,'active',go.m_IsActive,'state',d.m_InitialState,'wrap',d.m_WrapMode,out)
