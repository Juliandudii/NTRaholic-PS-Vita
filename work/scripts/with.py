# objects of a level that carry a script
import sys,os,json,struct,UnityPy
G,S,lv,cl=sys.argv[1:5]; ms=json.load(open(S+'/monoscripts.json')); e=UnityPy.load(os.path.join(G,lv)); f=[x for x in e.files.values() if hasattr(x,'objects')][0]; par={}; own={}; nm={}
for o in f.objects.values():
    if o.type.name in('Transform','RectTransform'): t=o.read_typetree(); par[o.path_id]=(t['m_GameObject']['m_PathID'],t['m_Father']['m_PathID']); own[t['m_GameObject']['m_PathID']]=o.path_id
    elif o.type.name=='GameObject': d=o.read_typetree(); nm[o.path_id]=d['m_Name']+('' if d['m_IsActive'] else '(off)')
for o in f.objects.values():
    if o.type.name!='MonoBehaviour': continue
    r=o.get_raw_data(); k=ms.get(str(struct.unpack_from('<iq',r,16)[1]),['','',''])[2]
    if k in cl.split(','):
        t=own[struct.unpack_from('<iq',r,0)[1]]; p=[]
        while t: g,u=par[t]; p.append(nm[g]); t=u
        print(k,'/'.join(reversed(p)))
