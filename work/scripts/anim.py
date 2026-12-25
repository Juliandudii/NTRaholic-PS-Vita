import sys, os, json, UnityPy
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
G=sys.argv[1]
def work(f):
    from UnityPy.enums import ClassIDType
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    clips=[]; ctrls=[]
    for o in sf.objects.values():
        if o.type.name=='AnimationClip':
            t=o.read_typetree(); mc=t['m_MuscleClip']; c=mc['m_Clip']['data'] if 'data' in mc['m_Clip'] else mc['m_Clip']
            b=Counter(); 
            for g in t['m_ClipBindingConstant']['genericBindings']:
                try: ty=ClassIDType(g['typeID']).name
                except Exception: ty=str(g['typeID'])
                b[(ty,'pptr' if g['isPPtrCurve'] else g['customType'] if g['customType'] else 'attr' if ty not in('Transform',) else {1:'pos',2:'rot',3:'scale',4:'euler'}.get(g['attribute'],g['attribute']))]+=1
            clips.append(dict(file=f,name=t['m_Name'],len=mc['m_StopTime']-mc['m_StartTime'],loop=mc['m_LoopTime'],rate=t['m_SampleRate'],b=[[k[0],str(k[1]),v] for k,v in b.items()],pptr=len(t['m_ClipBindingConstant']['pptrCurveMapping']),events=len(t['m_Events']),evn=[e['functionName'] for e in t['m_Events']],stream=c['m_StreamedClip']['curveCount'] if isinstance(c['m_StreamedClip'],dict) else 0,dense=c['m_DenseClip']['m_CurveCount'],const=len(c['m_ConstantClip']['data']) ))
        elif o.type.name=='AnimatorController':
            t=o.read_typetree(); c=t['m_Controller']; layers=len(c['m_LayerArray']); st=tr=bt=any_=0; cond=Counter()
            for s in c['m_StateMachineArray']:
                s=s['data']; any_+=len(s['m_AnyStateTransitionConstantArray']); 
                for q in s['m_StateConstantArray']:
                    q=q['data']; st+=1; tr+=len(q['m_TransitionConstantArray'])
                    for bn in q['m_BlendTreeConstantArray']:
                        n=len(bn['data']['m_NodeArray']); bt+=(n>1)
                    for x in q['m_TransitionConstantArray']:
                        for k in x['data']['m_ConditionConstantArray']: cond[k['data']['m_ConditionMode']]+=1
            ctrls.append(dict(file=f,name=t['m_Name'],layers=layers,states=st,trans=tr,any=any_,blend=bt,params=len(c['m_Values']['data']['m_ValueArray']),clips=len(t['m_AnimationClips']),cond=dict(cond),smb=len(t.get('m_StateMachineBehaviours',[]))))
    return clips,ctrls
fs=['resources.assets']+[f'sharedassets{i}.assets' for i in range(8)]
with ProcessPoolExecutor(4) as ex: R=list(ex.map(work,fs))
clips=[c for a,_ in R for c in a]; ctrls=[c for _,a in R for c in a]
json.dump(dict(clips=clips,ctrls=ctrls),open('anim.json','w'),ensure_ascii=False)
print('clips',len(clips),'controllers',len(ctrls))
bt=Counter(); usage=Counter()
for c in clips:
    for ty,k,v in c['b']: bt[(ty,k)]+=v; usage[(ty,k)]+=1
print('\nbindings (type,kind): curves / clips using');
for k,v in bt.most_common(40): print(f"  {k}: {v} / {usage[k]}")
print('\nlooping',sum(c['loop'] for c in clips),'events clips',sum(1 for c in clips if c['events']),'event fns',Counter(e for c in clips for e in c['evn']).most_common(60))
print('sprite-swap-only clips',sum(1 for c in clips if c['b'] and all(k=='pptr' for _,k,_ in c['b'])),' zero-binding',sum(1 for c in clips if not c['b']))
print('controllers: states',sum(c['states'] for c in ctrls),'transitions',sum(c['trans'] for c in ctrls),'any',sum(c['any'] for c in ctrls),'blendtrees',sum(c['blend'] for c in ctrls),'multi-layer',sum(1 for c in ctrls if c['layers']>1),'SMBs',sum(c['smb'] for c in ctrls))
print('cond modes',sum((Counter(c['cond']) for c in ctrls),Counter())); print('biggest',sorted([(c['states'],c['trans'],c['name'],c['file']) for c in ctrls],reverse=True)[:12])
