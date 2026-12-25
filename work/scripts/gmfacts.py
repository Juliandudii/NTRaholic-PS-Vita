import os, UnityPy, json
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
env=UnityPy.load(os.path.join(G,'globalgamemanagers')); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
for o in sf.objects.values():
    n=o.type.name
    if n in('TagManager','TimeManager','Physics2DSettings','BuildSettings','AudioManager'):
        d=o.read_typetree(); 
        if n=='BuildSettings': d={'scenes':d['scenes'],'v':d['m_Version']}
        print(n,json.dumps(d,default=str)[:1800])
    if n=='InputManager':
        d=o.read_typetree(); print(n,[(a['m_Name'],a['positiveButton'],a['negativeButton'],a['altPositiveButton'],a['altNegativeButton'],a['type'],a['axis'],a['gravity'],a['sensitivity'],a['snap']) for a in d['m_Axes']][:40])
