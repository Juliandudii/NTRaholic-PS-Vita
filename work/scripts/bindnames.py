# resolve animated property hashes to names
import json, glob, zlib, re, os, UnityPy
from collections import Counter, defaultdict
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip()
env=UnityPy.load(os.path.join(G,'globalgamemanagers.assets')); ms={}
for o in env.objects:
    if o.type.name=='MonoScript': d=o.read_typetree(); ms[o.path_id]=(d['m_AssemblyName'],d['m_Namespace'],d['m_ClassName'])
import UnityPy.enums as E
tot=Counter(); ex={}
for f in glob.glob(S+'/bind_*.json'):
    fn=os.path.basename(f)[5:-5]
    ext=[]; e2=UnityPy.load(os.path.join(G,fn)); sf=[x for x in e2.files.values() if hasattr(x,'externals')][0]; ext=[x.name for x in sf.externals]
    for k,v,n in json.load(open(f)):
        t,a,ct,pp,sp,sfid=k; s=''
        if t==114:
            src=ext[sfid-1] if sfid else fn; s='.'.join(ms[sp][1:]).strip('.') if src.endswith('globalgamemanagers.assets') and sp in ms else f'?{src}:{sp}'
        tot[(t,a,ct,pp,s)]+=v; ex[(t,a,ct,pp,s)]=n
cand=set()
for base in ['m_Color','m_LocalPosition','m_LocalScale','m_LocalRotation','m_AnchoredPosition','m_SizeDelta','m_AnchorMin','m_AnchorMax','m_Pivot','m_Offset','m_Size','m_LocalEulerAngles','m_fontColor','m_FontData','m_EffectColor','m_EffectDistance','m_UVRect','m_RaycastPadding','material._Color','m_BackGroundColor','m_NormalizedViewPortRect','m_Position','m_TintColor','m_Colors']:
    cand.add(base)
    for x in 'xyzwrgba': cand.add(base+'.'+x)
for x in ['m_IsActive','m_Enabled','m_Sprite','m_FlipX','m_FlipY','m_FillAmount','m_Alpha','m_Interactable','m_BlocksRaycasts','m_Volume','m_audioClip','m_Pitch','m_Text','m_text','orthographic size','field of view','m_SortingOrder','m_Texture','m_Mesh','m_Value','weight','m_Weight','m_fontSize','m_FontData.m_FontSize','m_Radius','m_Mode','Mute','Loop','Opacity','Value','m_Mute','m_Loop','m_PlayOnAwake','m_AnchoredPosition3D.z','m_LocalPosition.z','m_Materials.Array.data[0]','m_Spacing','m_LineSpacing','m_AnchorPosition.x']: cand.add(x)
for f in glob.glob(S+'/src/Assembly-CSharp/**/*.cs',recursive=True)+glob.glob(S+'/src/UnityEngine.UI/**/*.cs',recursive=True)+glob.glob(S+'/src/Unity.TextMeshPro/**/*.cs',recursive=True)+glob.glob(S+'/src/Unity.Postprocessing.Runtime/**/*.cs',recursive=True)+glob.glob(S+'/src/Cinemachine/**/*.cs',recursive=True):
    for m in re.finditer(r'\b([A-Za-z_]\w*)\s*(?:=[^;]*)?;',open(f,encoding='utf-8-sig').read()):
        n=m.group(1); cand.add(n)
        for x in ('.x','.y','.z','.w','.r','.g','.b','.a'): cand.add(n+x)
H={zlib.crc32(c.encode()):c for c in cand}
ids={1:'GameObject',4:'Transform',20:'Camera',23:'MeshRenderer',58:'CircleCollider2D',61:'BoxCollider2D',82:'AudioSource',95:'Animator',114:'Mono',198:'ParticleSystem',212:'SpriteRenderer',222:'CanvasRenderer',223:'Canvas',224:'RectTransform',225:'CanvasGroup',331:'SpriteMask'}
for (t,a,ct,pp,s),v in sorted(tot.items(),key=lambda x:(x[0][0],-x[1])): print(ids.get(t,t),s,'| custom',ct,'| pptr',pp,'|',H.get(a,a),v,'| e.g.' if a not in H and a>10 else '',ex[(t,a,ct,pp,s)] if a not in H and a>10 else '')
