import sys, os, json, UnityPy
from collections import Counter, defaultdict
G=sys.argv[1]
def load(f):
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; return env,sf
_,gm=load('globalgamemanagers.assets')
ms={}
for o in gm.objects.values():
    if o.type.name=='MonoScript':
        t=o.read_typetree(); ms[o.path_id]=(t['m_AssemblyName'].replace('.dll',''),t['m_Namespace'],t['m_ClassName'])
json.dump({str(k):v for k,v in ms.items()},open('monoscripts.json','w'))
import struct
res={}; perfile=defaultdict(Counter)
for f in sorted(os.listdir(G)):
    if not (f.endswith('.assets') or f.startswith('level')): continue
    env,sf=load(f)
    ext=[os.path.basename(e.path).lower() for e in sf.externals]
    for o in sf.objects.values():
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        # m_GameObject PPtr(4+8) m_Enabled(1+3) m_Script PPtr(4+8)
        go_f,go_p,en,sc_f,sc_p=struct.unpack_from('<iqB3xiq',raw,0)
        c=ms.get(sc_p) if sc_f and ext[sc_f-1]=='globalgamemanagers.assets' else None
        key='.'.join(x for x in (c[1],c[2]) if x) if c else f'?{sc_f}:{sc_p}'
        perfile[f][(c[0] if c else '?',key)]+=1
tot=Counter(); 
for f,c in perfile.items(): tot.update(c)
json.dump({f:[[a,k,n] for (a,k),n in c.items()] for f,c in perfile.items()},open('monob_usage.json','w'))
byasm=Counter()
for (a,k),n in tot.items(): byasm[a]+=n
print("instances by assembly:",byasm.most_common())
print("distinct classes used:",len(tot))
def show(title,flt,n=80):
    print(f"\n== {title}")
    for (a,k),v in [x for x in tot.most_common() if flt(*x[0])][:n]: print(f"{v:6d}  {k}   [{a}]")
show('non game-code',lambda a,k:a!='Assembly-CSharp',90)
show('Assembly-CSharp middleware',lambda a,k:a=='Assembly-CSharp' and '.' in k,80)
g=[(k,v) for (a,k),v in tot.items() if a=='Assembly-CSharp' and '.' not in k]
print("\n== game scripts (global ns) attached:",len(g),"classes",sum(v for _,v in g),"instances"); print(', '.join(f"{k}x{v}" for k,v in sorted(g,key=lambda x:-x[1])[:70]))
