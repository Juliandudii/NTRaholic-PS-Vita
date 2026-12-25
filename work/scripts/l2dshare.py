# Share of a scene's objects that belongs to Live2D / Spine model subtrees, and to any inactive subtree.
import sys,os,json,struct,UnityPy
from collections import Counter,defaultdict
G,S,i=sys.argv[1],sys.argv[2],int(sys.argv[3]); ms=json.load(open(S+'/monoscripts.json'))
env=UnityPy.load(os.path.join(G,f'level{i}')); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
go={};tr={};kids=defaultdict(list);comp=defaultdict(list);model=[];mesh_of={}
for o in sf.objects.values():
    n=o.type.name
    if n=='GameObject': go[o.path_id]=o.read_typetree()
    elif n in('Transform','RectTransform'):
        t=o.read_typetree(); tr[o.path_id]=(t['m_GameObject']['m_PathID'],t['m_Father']['m_PathID']); kids[t['m_Father']['m_PathID']].append(o.path_id)
    elif n=='MonoBehaviour':
        raw=o.get_raw_data(); g=struct.unpack_from('<iq',raw,0)[1]; k=ms.get(str(struct.unpack_from('<iq',raw,16)[1]),['','',''])[2]
        if k=='CubismModel': model.append(g)
    elif n=='MeshFilter':
        d=o.read_typetree(); m=d['m_Mesh']; 
        if m['m_FileID']==0 and m['m_PathID']: mesh_of[d['m_GameObject']['m_PathID']]=(m['m_PathID'])
g2t={v[0]:k for k,v in tr.items()}
def sub(t):
    st=[t]; out=[]
    while st: x=st.pop(); out.append(x); st+=kids[x]
    return out
def count(ts):
    n=0;b=0;meshes=set()
    for t in ts:
        g=tr[t][0]; n+=1+len(go[g]['m_Component'])
        if g in mesh_of: meshes.add(mesh_of[g])
    return n+len(meshes),len(meshes)
tot=len(sf.objects); L=set()
for g in model: L|=set(sub(g2t[g]))
nl,me=count(L)
dead=set(); 
for t,(g,f) in tr.items():
    if not go[g]['m_IsActive'] and t not in dead: dead|=set(sub(t))
nd,_=count(dead)
actm=0
for g in model:
    t=g2t[g]; a=True
    while t: a=a and bool(go[tr[t][0]]['m_IsActive']); t=tr[t][1]
    actm+=a
print(f"scene {i}: objects {tot}; Live2D models {len(model)} (active on load {actm}) hold {nl} objects = {100*nl/tot:.0f}% (incl. {me} meshes); all inactive subtrees hold {nd} = {100*nd/tot:.0f}%; inactive but not Live2D {count(dead-L)[0]}")
