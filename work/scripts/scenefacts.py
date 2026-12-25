# Per scene: cameras, canvases, post-processing, login/steam objects and whether they are active on load.
import sys,os,json,struct,UnityPy
from collections import Counter
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S,i=sys.argv[1],sys.argv[2],int(sys.argv[3]); ms=json.load(open(S+'/monoscripts.json'))
gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
env=UnityPy.load(os.path.join(G,f'level{i}')); env.typetree_generator=gen
sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
go={};tr={};rest=[]
for o in sf.objects.values():
    n=o.type.name
    if n=='GameObject': go[o.path_id]=o.read_typetree()
    elif n in('Transform','RectTransform'): t=o.read_typetree(); tr[o.path_id]=(t['m_GameObject']['m_PathID'],t['m_Father']['m_PathID'])
    else: rest.append(o)
g2t={v[0]:k for k,v in tr.items()}
def path(g):
    p=[];t=g2t.get(g);a=True
    while t: d=go[tr[t][0]]; p.append(d['m_Name']); a=a and bool(d['m_IsActive']); t=tr[t][1]
    return '/'.join(reversed(p)),a
out=[]
for o in rest:
    n=o.type.name
    if n=='Camera':
        d=o.read_typetree(); p,a=path(d['m_GameObject']['m_PathID']); print(f"[{i}] Camera active={a and bool(d['m_Enabled'])} ortho={d['orthographic']} size={d['orthographic size']:.2f} depth={d['m_Depth']} rt={d['m_TargetTexture']['m_PathID']!=0} clear={d['m_ClearFlags']} {p[-60:]}")
    elif n=='Canvas':
        d=o.read_typetree(); p,a=path(d['m_GameObject']['m_PathID']); out.append((d['m_RenderMode'],a and bool(d['m_Enabled'])))
    elif n=='MonoBehaviour':
        raw=o.get_raw_data(); c=ms.get(str(struct.unpack_from('<iq',raw,16)[1]),['','',''])[2]
        if c in('PostProcessVolume','PostProcessLayer','login_button','SteamManager','SteamHelper','SteamRunner','patreon_button','StandaloneInputModule','PixelPerfectCamera'):
            p,a=path(struct.unpack_from('<iq',raw,0)[1]); d=o.read_typetree(); x=''
            if c=='PostProcessVolume': x=f"global={d['isGlobal']} weight={d['weight']} profile={d['sharedProfile']}"
            if c=='PostProcessLayer': x=f"aa={d.get('antialiasingMode')} layer={d['volumeLayer']}"
            if c=='login_button': x=f"login={path(d['login']['m_PathID']) if d['login']['m_PathID'] else None}"
            print(f"[{i}] {c} active={a and raw[12]!=0} {p[-70:]} {x}")
print(f"[{i}] canvases (mode 0=overlay 1=camera 2=world, active): {dict(Counter(out))}")
