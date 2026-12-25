# For one scene: which textures do renderers reference, and which belong to objects active when the scene loads?
import sys,os,json,struct,UnityPy
from collections import Counter,defaultdict
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S,idx=sys.argv[1],sys.argv[2],int(sys.argv[3])
ms=json.load(open(S+'/monoscripts.json'))
gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
envs={}; sfs={}
def get(f):
    f=f.lower()
    if f not in sfs:
        real=next((x for x in os.listdir(G) if x.lower()==f),None)
        if not real: sfs[f]=None; return None
        env=UnityPy.load(os.path.join(G,real)); env.typetree_generator=gen; envs[f]=env
        sfs[f]=[x for x in env.files.values() if hasattr(x,'objects')][0]
    return sfs[f]
def res(f,p):  # PPtr -> (file,pid)
    fid,pid=p['m_FileID'],p['m_PathID']
    if pid==0: return None
    if fid==0: return (f,pid)
    ex=get(f).externals
    if fid<0 or fid>len(ex): bad[f]+=1; return None   # misread field, not a real reference
    return (os.path.basename(ex[fid-1].path).lower(),pid)
bad=Counter(); cache={}
def tt(k):
    if k in cache: return cache[k]
    sf=get(k[0]); o=sf.objects.get(k[1]) if sf else None
    try: r=(o.type.name,o.read_typetree()) if o else None
    except Exception as e: r=(o.type.name,None)
    cache[k]=r; return r
def pptrs(x,f,out):
    if isinstance(x,dict):
        if 'm_FileID' in x and 'm_PathID' in x and len(x)==2:
            k=res(f,x); 
            if k: out.append(k)
        else:
            for v in x.values(): pptrs(v,f,out)
    elif isinstance(x,(list,tuple)):
        for v in x: pptrs(v,f,out)
texof={}
def textures(k,depth=0):  # textures reachable from an asset (sprite, material, spine asset ...), never through GameObjects or MonoScripts
    if k in texof: return texof[k]
    texof[k]=set(); r=tt(k)
    if not r: return texof[k]
    t,d=r; s=set()
    if t in('Texture2D','RenderTexture'): s={k}
    elif d is not None and depth<6 and t in('Sprite','Material','MonoBehaviour','Font','SpriteAtlas','AnimatorController','AnimatorOverrideController','AnimationClip'):
        if t=='Sprite':
            for q in (d['m_RD']['texture'],d['m_RD']['alphaTexture']):
                z=res(k[0],q)
                if z: s|=textures(z,depth+1)
        else:
            L=[]; pptrs(d,k[0],L)
            for z in L:
                rr=tt(z) if z!=k else None
                if rr and rr[0] in('Texture2D','Sprite','Material','MonoBehaviour','AnimationClip','AnimatorController','Font'):
                    if t=='MonoBehaviour' and rr[0]=='MonoBehaviour' and depth>3: continue
                    s|=textures(z,depth+1)
    texof[k]=s; return s
f=f'level{idx}'; sf=get(f)
go={};tr={};comp_go={}
others=[]
for o in sf.objects.values():
    n=o.type.name
    if n=='GameObject': go[o.path_id]=o.read_typetree()
    elif n in('Transform','RectTransform'):
        t=o.read_typetree(); tr[o.path_id]=(t['m_GameObject']['m_PathID'],t['m_Father']['m_PathID'],t['m_Children'],t['m_LocalScale'])
    elif n in('SpriteRenderer','MonoBehaviour','ParticleSystemRenderer','MeshRenderer','SkinnedMeshRenderer','SpriteMask','Animator','LineRenderer','TrailRenderer'): others.append(o)
go_tr={v[0]:k for k,v in tr.items()}
act={}
def active(tid):
    path=[]; t=tid
    while t and t not in act: path.append(t); t=tr[t][1] if t in tr else 0
    a=act.get(t,True) if t else True
    for t in reversed(path): a=a and bool(go[tr[t][0]]['m_IsActive']); act[t]=a
    return act[tid]
use=defaultdict(lambda:[False,Counter(),False]) # tex -> [active, component kinds, only via script field]
script=defaultdict(set); kinds=Counter(); akinds=Counter(); live=Counter(); fail=Counter()
VIS={'Image','RawImage','CubismRenderer','SkeletonAnimation','SkeletonMecanim','SkeletonGraphic','PsLayerSprite','PsLayerImage','PsGroup','SpriteShapeController'}
animtex={'a':set(),'i':set()}
for o in others:
    n=o.type.name
    if n=='MonoBehaviour':
        raw=o.get_raw_data(); gp=struct.unpack_from('<iq',raw,0)[1]; sfid,spid=struct.unpack_from('<iq',raw,16)
        c=ms.get(str(spid),['?','','?']); name=c[2]
        en=raw[12]!=0
    else: name=n; en=True
    try: d=o.read_typetree()
    except Exception as e: fail[name]+=1; continue
    if n!='MonoBehaviour': gp=d['m_GameObject']['m_PathID']; en=bool(d.get('m_Enabled',1))
    if gp not in go_tr: continue
    a=active(go_tr[gp]) and en
    kinds[name]+=1; akinds[name]+=a
    if name=='CubismModel': live['active' if a else 'inactive']+=1
    if n=='Animator':
        k=res(f,d['m_Controller']) if d['m_Controller']['m_PathID'] else None
        if k: animtex['a' if a else 'i']|=textures(k)
        continue
    L=[]
    if n=='SpriteRenderer' or n=='SpriteMask': pptrs({'s':d['m_Sprite'],'m':d['m_Materials']},f,L)
    elif n=='MonoBehaviour': pptrs({k:v for k,v in d.items() if k not in('m_Script','m_GameObject')},f,L)
    else: pptrs(d.get('m_Materials',[]),f,L)
    T=set()
    for k in L:
        if k[0]==f:
            r=sf.objects.get(k[1]); 
            if r is None or r.type.name not in('Material','Texture2D','Sprite'): continue
        T|=textures(k)
    vis = n!='MonoBehaviour' or name in VIS
    for t in T:
        if vis: use[t][0]|=a; use[t][1][name]+=1
        else: script[t].add(name)
R=lambda s:[list(x) for x in s]
json.dump(dict(scene=idx,active=R(t for t,v in use.items() if v[0]),rendered=R(use),script=R(script),anim_active=R(animtex['a']),anim_inactive=R(animtex['i']),kinds=kinds,akinds=akinds,live=live,fail=fail,gos=len(go),active_gos=sum(1 for g in go if g in go_tr and active(go_tr[g]))),open(f'{S}/ws_{idx}.json','w'))
print(f"scene {idx}: GameObjects {len(go)} active {sum(1 for g in go if g in go_tr and active(go_tr[g]))}; textures on active renderers {sum(1 for v in use.values() if v[0])}, on any renderer {len(use)}, script-only {len(set(script)-set(use))}, via active animators {len(animtex['a'])}; Cubism {dict(live)}; unreadable {dict(fail)}; bad refs {dict(bad)}")
