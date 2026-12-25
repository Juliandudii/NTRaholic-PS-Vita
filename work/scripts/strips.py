# wide dark images or sprites of a level file: object paths, colours and sizes
import sys,os,json,struct,UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S,lv=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json')); gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
env=UnityPy.load(os.path.join(G,lv)); env.typetree_generator=gen; sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; tr={}; go={}; nm={}
for o in sf.objects.values():
    n=o.type.name
    if n in('Transform','RectTransform'): t=o.read_typetree(); tr[o.path_id]=t; go[t['m_GameObject']['m_PathID']]=o.path_id
    elif n=='GameObject': d=o.read_typetree(); nm[o.path_id]=(d['m_Name'],d['m_IsActive'])
def path(g):
    p=[]; t=go.get(g)
    while t: d=tr[t]; a,b=nm[d['m_GameObject']['m_PathID']]; p.append(a+('' if b else '(off)')); t=d['m_Father']['m_PathID']
    return '/'.join(reversed(p))
for o in sf.objects.values():
    if o.type.name!='MonoBehaviour': continue
    r=o.get_raw_data()
    if ms.get(str(struct.unpack_from('<iq',r,16)[1]),['','',''])[2]!='Image': continue
    d=o.read_typetree(); c=d['m_Color']; g=d['m_GameObject']['m_PathID']; t=tr[go[g]]
    if c['a']>.5 and c['r']+c['g']+c['b']<.05 and 'm_SizeDelta' in t:
        z=t['m_SizeDelta']; 
        if z['x']>1200 or t['m_AnchorMax']['x']-t['m_AnchorMin']['x']>.9: print(path(g),'size',z,'anchors',t['m_AnchorMin'],t['m_AnchorMax'],'pos',t['m_AnchoredPosition'])
