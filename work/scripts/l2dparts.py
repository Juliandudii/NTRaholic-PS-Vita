# What a Live2D model is made of in the data: objects under Drawables / Parameters / Parts, foreign components there, and what else points at a drawable.
import sys,os,json,struct,UnityPy
from collections import Counter,defaultdict
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json'))
env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
go={};tr={};kids=defaultdict(list);cls={};model=[]
for o in sf.objects.values():
    n=o.type.name
    if n=='GameObject': go[o.path_id]=o.read_typetree()
    elif n in('Transform','RectTransform'):
        t=o.read_typetree(); tr[o.path_id]=(t['m_GameObject']['m_PathID'],t['m_Father']['m_PathID']); kids[t['m_Father']['m_PathID']].append(o.path_id)
    if n=='MonoBehaviour':
        raw=o.get_raw_data(); g=struct.unpack_from('<iq',raw,0)[1]; k=ms.get(str(struct.unpack_from('<iq',raw,16)[1]),['','','?'])[2]; cls[o.path_id]=k
        if k=='CubismModel': model.append(g)
    else: cls[o.path_id]=n
g2t={v[0]:k for k,v in tr.items()}
def sub(t):
    st=[t];out=[]
    while st: x=st.pop(); out.append(x); st+=kids[x]
    return out
per=Counter();comp=defaultdict(Counter);own={}
for g in model:
    root=g2t[g]
    for c in kids[root]:
        nm=go[tr[c][0]]['m_Name']; nm=nm if nm in('Drawables','Parameters','Parts') else 'other'
        for t in sub(c):
            gg=tr[t][0]; per[nm]+=1+len(go[gg]['m_Component'])
            for x in go[gg]['m_Component']:
                p=x['component']['m_PathID']; comp[nm][cls.get(p,'?')]+=1; own[p]=nm
            own[gg]=nm
    per['root']+=1+len(go[g]['m_Component'])
    for x in go[g]['m_Component']: comp['root'][cls.get(x['component']['m_PathID'],'?')]+=1
# aligned scan: which scripts OUTSIDE the models point at an object under Drawables
D={k for k,v in own.items() if v=='Drawables'}; ref=Counter()
for o in sf.objects.values():
    if o.path_id in own or o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    for i in range(0,len(raw)-11,4):
        fid,pid=struct.unpack_from('<iq',raw,i)
        if fid==0 and pid in D: ref[cls[o.path_id]]+=1
json.dump(dict(per=per,comp=comp,ref=ref,models=len(model),objects=len(sf.objects)),open(f'{S}/l2dparts_{f}.json','w'))
print(f,'models',len(model),'objects by group',dict(per)); 
for k in comp: print('   ',k,dict(comp[k].most_common(14)))
print('    scripts outside the drawables that reference one:',dict(ref))
