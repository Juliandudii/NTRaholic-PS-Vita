# animator controllers: ctl.py G file pathid-or-gameobject-name [path filter]
import sys,os,UnityPy,zlib,struct
G,f,key=sys.argv[1:4]; flt=sys.argv[4] if len(sys.argv)>4 else None
env=UnityPy.load(*[os.path.join(G,x) for x in dict.fromkeys([f,f.replace('level','sharedassets')+'.assets' if f.startswith('level') else f,'resources.assets','sharedassets0.assets','globalgamemanagers.assets'])])
sf=[s for n,s in env.files.items() if os.path.basename(n)==f][0]; cs=[]
if key.lstrip('-').isdigit(): cs=[(key,sf.objects[int(key)].read())]
else:
    for o in sf.objects.values():
        if o.type.name=='Animator':
            a=o.read(); 
            if a.m_GameObject.read().m_Name==key and a.m_Controller.path_id: cs.append((key+' animator %d enabled %s'%(o.path_id,a.m_Enabled),a.m_Controller.read()))
def show(n,c):
    print('==',n,'controller',c.m_Name); tos=dict(c.m_TOS); k=c.m_Controller; vals=k.m_Values.data.m_ValueArray; dv=k.m_DefaultValues.data
    for v in vals: print('  parameter',tos.get(v.m_ID,v.m_ID),'type',v.m_Type,'index',v.m_Index)
    print('  defaults',dv.m_FloatValues,dv.m_IntValues,dv.m_BoolValues)
    clips=[p.read() if p.path_id else None for p in c.m_AnimationClips]
    def cond(t): return [(q.data.m_ConditionMode,tos.get(q.data.m_EventID,q.data.m_EventID),round(q.data.m_EventThreshold,3)) for q in t.m_ConditionConstantArray]
    for li,l in enumerate(k.m_LayerArray):
        l=l.data; sm=k.m_StateMachineArray[l.m_StateMachineIndex].data; print('  layer',li,tos.get(l.m_Binding,l.m_Binding),'weight',l.m_DefaultWeight,'mode',getattr(l,'_int__m_LayerBlendingMode',getattr(l,'m__int__m_LayerBlendingMode','?')),'default state',sm.m_DefaultState)
        for i,s in enumerate(sm.m_StateConstantArray):
            s=s.data; cid=s.m_BlendTreeConstantArray[0].data.m_NodeArray[0].data.m_ClipID if s.m_BlendTreeConstantArray else None; cl=clips[cid] if cid is not None and cid<len(clips) else None
            print('   state',i,tos.get(s.m_FullPathID,s.m_FullPathID),'speed',s.m_Speed,'wd',s.m_WriteDefaultValues,'loop',s.m_Loop,'clip',cl and cl.m_Name,cl and ('%.2f-%.2f loop %s'%(cl.m_MuscleClip.m_StartTime,cl.m_MuscleClip.m_StopTime,cl.m_MuscleClip.m_LoopTime)))
            for t in s.m_TransitionConstantArray: t=t.data; print('      ->',t.m_DestinationState,'exit',t.m_HasExitTime,round(t.m_ExitTime,3),'dur',round(t.m_TransitionDuration,3),'fixed',t.m_HasFixedDuration,'offset',round(t.m_TransitionOffset,3),cond(t))
        for t in sm.m_AnyStateTransitionConstantArray: t=t.data; print('   any ->',t.m_DestinationState,'exit',t.m_HasExitTime,round(t.m_ExitTime,3),'dur',round(t.m_TransitionDuration,3),'self',t.m_CanTransitionToSelf,cond(t))
        for i,s in enumerate(sm.m_SelectorStateConstantArray): s=s.data; print('   selector',30000+i,'entry' if s.m_IsEntry else 'exit',[(t.data.m_Destination,cond(t.data)) for t in s.m_TransitionConstantArray])
    if flt is not None:
        for cl in clips:
            if not cl: continue
            b=cl.m_ClipBindingConstant.genericBindings; print('  clip',cl.m_Name,'curves',len(b),'streamed',cl.m_MuscleClip.m_Clip.data.m_StreamedClip.curveCount,'const',len(cl.m_MuscleClip.m_Clip.data.m_ConstantClip.data)); at=0
            for g in b:
                p=tos.get(g.path,g.path)
                dim=(4 if g.attribute==2 else 3) if g.typeID in(4,224) and 1<=g.attribute<=4 else 1
                if flt in str(p): print('     ',p,'type',g.typeID,'attr',g.attribute,'custom',g.customType,'pptr',g.isPPtrCurve,'curve',at)
                at+=dim
for n,c in cs: show(n,c)
