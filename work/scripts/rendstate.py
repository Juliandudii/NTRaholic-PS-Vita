# Do any Live2D drawables carry hand-made settings (tint, order, own material) that a generated renderer would lose?
import sys,os,json,struct,UnityPy
from collections import Counter,defaultdict
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json'))
gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
env=UnityPy.load(os.path.join(G,f)); env.typetree_generator=gen; sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
R=defaultdict(Counter);C=defaultdict(Counter);n=0;act=Counter();fields=None
for o in sf.objects.values():
    if o.type.name=='GameObject': continue
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data(); k=ms.get(str(struct.unpack_from('<iq',raw,16)[1]),['','','?'])[2]
    if k not in('CubismRenderer','CubismRenderController','CubismMaskController'): continue
    d=o.read_typetree(); T=R if k=='CubismRenderer' else C
    if k=='CubismRenderer': n+=1
    for a,b in d.items():
        if a in('m_GameObject','m_Script','m_Name','m_Enabled'): 
            if a=='m_Enabled': T[k+'.enabled'][b]+=1
            continue
        if isinstance(b,dict) and 'm_PathID' in b: b='set' if b['m_PathID'] else 'null'
        elif isinstance(b,dict): b=tuple(round(v,3) if isinstance(v,float) else str(v)[:20] for v in b.values())
        elif isinstance(b,list): b=f'list{len(b)>0}'
        elif isinstance(b,float): b=round(b,3)
        T[k+'.'+a][b]+=1
print(f,'renderers',n)
for T in(R,C):
    for k,v in T.items(): print('   ',k,dict(v.most_common(4)),'' if len(v)<=4 else f'({len(v)} values)')
