import sys,os,UnityPy
G,f=sys.argv[1:3]; want=set(map(int,sys.argv[3].split(','))) if len(sys.argv)>3 else None
env=UnityPy.load(os.path.join(G,f))
for o in env.objects:
    if o.type.name=='AnimationClip' and (want is None or o.path_id in want):
        m=o.read(); mc=m.m_MuscleClip; print(o.path_id,repr(m.m_Name),'start',mc.m_StartTime,'stop',round(mc.m_StopTime,3),'loop',mc.m_LoopTime,'events',[(round(e.time,3),e.functionName,e.intParameter) for e in m.m_Events],'bindings',len(m.m_ClipBindingConstant.genericBindings))
