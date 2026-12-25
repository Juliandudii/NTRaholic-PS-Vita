import sys,os,collections,UnityPy
G=sys.argv[1]; c=collections.Counter()
for f in ['level%d'%i for i in range(8)]+['resources.assets']:
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    for o in sf.objects.values():
        if o.type.name=='PlayableDirector': t=o.read_typetree(); c[(f,'en',t['m_Enabled'],'init',t['m_InitialState'],'wrap',t['m_WrapMode'],'upd',t['m_DirectorUpdateMode'],'t0',t['m_InitialTime'],'asset',bool(t['m_PlayableAsset']['m_PathID']),'binds',len(t['m_SceneBindings']))]+=1
        if o.type.name=='Animator': t=o.read_typetree(); c[('Animator','cull',t['m_CullingMode'],'upd',t['m_UpdateMode'],'root',t['m_ApplyRootMotion'],'keep',t['m_KeepAnimatorControllerStateOnDisable'])]+=1
for k,v in c.most_common(60): print(v,k)
