# stored sizes of the album's pictures: for every photo the big one and the small one (numbers only)
import UnityPy,os,struct,json
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
env=UnityPy.load(os.path.join(G,'level2')); f=env.file if hasattr(env,'file') else list(env.files.values())[0]
gos={};tr={};mb=[]
for o in env.objects:
    if o.type.name=='GameObject': gos[o.path_id]=o.read_typetree()
    elif o.type.name in('Transform','RectTransform'): tr[o.path_id]=o.read_typetree()
    elif o.type.name=='MonoBehaviour': mb.append(o)
def path(go):
    t=next((c['component']['m_PathID'] for c in gos[go]['m_Component'] if c['component']['m_PathID'] in tr),0); p=[]
    while t: g=tr[t]['m_GameObject']['m_PathID']; p.append(gos[g]['m_Name']); t=tr[t]['m_Father']['m_PathID']
    return '/'.join(reversed(p))
ext=[os.path.basename(e.path) for e in f.externals]; want={}
for o in mb:
    r=o.get_raw_data(); own=struct.unpack_from('<iq',r,0)[1]
    if own not in gos: continue
    p=path(own)
    if p.endswith('/gallery/black_background/Image/photo') and len(r)>700:
        n=[(ext[a-1],b) for a,b in (struct.unpack_from('<iq',r,k) for k in range(28,len(r)-11,4)) if 0<a<=len(ext) and b>0]
        big=n
    if '/gallery/buttons/page' in p and p.endswith('/Image'):
        n=[(ext[a-1],b) for a,b in (struct.unpack_from('<iq',r,k) for k in range(28,len(r)-11,4)) if 0<a<=len(ext) and b>0]
        q=p.split('/buttons/page')[1].split('/'); want[int(q[0])*4+int(q[1][6:])-1]=n
A={}
def tex(fn,i):
    if fn not in A: A[fn]={o.path_id:o for o in UnityPy.load(os.path.join(G,fn)).objects if o.type.name=='Sprite'}
    s=A[fn].get(i)
    if s is None: return None
    d=s.read(); t=d.m_RD.texture; e=s.assets_file; fi=t.m_FileID; return (fn if fi==0 else os.path.basename(e.externals[fi-1].path), t.m_PathID, d.m_Name)
json.dump({'big':[tex(*b) for b in big],'small':[next((x for x in (tex(*w) for w in reversed(want.get(i) or [])) if x),None) for i in range(28)]},open('v2/61/gal/pids.json','w'))
print(len(big),'big',len([w for w in want.values() if w]),'small')
