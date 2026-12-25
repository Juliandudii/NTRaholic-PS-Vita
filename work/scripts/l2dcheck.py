import sys,os,struct,json,zlib,glob,UnityPy
from collections import defaultdict,Counter
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json'))
env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
go={};tr={};kids=defaultdict(list);cls={}
for o in sf.objects.values():
    n=o.type.name
    if n=='GameObject': t=o.read_typetree(); go[o.path_id]=(t['m_Name'],t['m_IsActive'],t['m_Layer'],[c['component']['m_PathID'] for c in t['m_Component']])
    elif n in('Transform','RectTransform'):
        t=o.read_typetree(); tr[o.path_id]=(t['m_GameObject']['m_PathID'],t['m_Father']['m_PathID'],t['m_LocalPosition'],t['m_LocalScale']); kids[t['m_Father']['m_PathID']].append(o.path_id)
    elif n=='MonoBehaviour': cls[o.path_id]=ms.get(str(struct.unpack_from('<iq',o.get_raw_data(),16)[1]),['','','?'])[2]
off=Counter(); lay=Counter(); hashes=set(); npos=0; scl=Counter(); rootl=Counter(); extra=Counter(); models=0
for t,(g,fa,p,s) in tr.items():
    if go[g][0]!='Drawables' or not fa: continue
    models+=1; rg=tr[fa][0]; rootl[go[rg][2]]+=1
    if (p['x'],p['y'],p['z'])!=(0,0,0): extra['Drawables moved']+=1
    for k in kids[t]:
        kg=tr[k][0]; off[go[kg][1]]+=1; lay[go[kg][2]]+=1; q=tr[k][2]; sc=tr[k][3]
        if abs(q['x'])+abs(q['y'])>1e-6: npos+=1
        scl[(round(sc['x'],3),round(sc['y'],3))]+=1; extra['kids of parts']+=len(kids[k])
        for c in go[kg][3]:
            if c in cls: extra[cls[c]]+=1
        # path hashes for every ancestor as animator root
        path='Drawables/'+go[kg][0]; hashes.add(zlib.crc32(path.encode())); a=fa
        while a: path=go[tr[a][0]][0]+'/'+path; hashes.add(zlib.crc32(path.encode())); a=tr[a][1]
print(f,'models',models,'active',dict(off),'layers',dict(lay),'root layers',dict(rootl),'moved parts',npos,'scales',scl.most_common(3),dict(extra))
json.dump(sorted(hashes),open(f'{S}/l2dhash_{f}.json','w'))
