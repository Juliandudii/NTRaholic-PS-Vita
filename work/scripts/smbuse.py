# mode ctl: controllers that carry state scripts. mode anim: which controller each Animator points to.
import sys,os,json,struct,UnityPy
G,S,mode,f=sys.argv[1:5]; env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
ext=[os.path.basename(e.path).lower() for e in sf.externals]; res=lambda p:[f.lower() if p[0]==0 else ext[p[0]-1],p[1]]; out=[]
if mode=='ctl':
    for o in sf.objects.values():
        if o.type.name in('AnimatorController','AnimatorOverrideController'):
            t=o.read_typetree(); b=t.get('m_StateMachineBehaviours') or []
            out.append([f.lower(),o.path_id,o.type.name,len(b),[res((x['m_FileID'],x['m_PathID'])) for x in b],res((t['m_Controller']['m_FileID'],t['m_Controller']['m_PathID'])) if 'm_Controller' in t and isinstance(t['m_Controller'],dict) and 'm_PathID' in t['m_Controller'] else None])
else:
    for o in sf.objects.values():
        if o.type.name=='Animator':
            t=o.read_typetree(); c=t['m_Controller']; out.append([f.lower(),o.path_id,res((c['m_FileID'],c['m_PathID'])) if c['m_PathID'] else None])
json.dump(out,open(f'{S}/smb_{mode}_{f}.json','w'))
