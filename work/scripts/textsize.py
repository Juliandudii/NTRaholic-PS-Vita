# CanvasScaler settings and on-screen text height at 960x544 (font size x canvas scale x object scale), active or not. Best-fit texts use their max size.
import sys,os,json,struct,UnityPy
from collections import Counter
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json'))
gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
env=UnityPy.load(os.path.join(G,f)); env.typetree_generator=gen; sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
tr={};g2t={};texts=[];scal={};mode={}
for o in sf.objects.values():
    n=o.type.name
    if n in('Transform','RectTransform'):
        t=o.read_typetree(); tr[o.path_id]=(t['m_GameObject']['m_PathID'],t['m_Father']['m_PathID'],abs(t['m_LocalScale']['y'])); g2t[t['m_GameObject']['m_PathID']]=o.path_id
    elif n=='Canvas': d=o.read_typetree(); mode[d['m_GameObject']['m_PathID']]=d['m_RenderMode']
    elif n=='MonoBehaviour':
        raw=o.get_raw_data(); k=ms.get(str(struct.unpack_from('<iq',raw,16)[1]),['','',''])[2]
        if k=='Text': d=o.read_typetree(); texts.append((d['m_GameObject']['m_PathID'],d['m_FontData']))
        elif k=='CanvasScaler': d=o.read_typetree(); r=d['m_ReferenceResolution']; scal[d['m_GameObject']['m_PathID']]=(d['m_UiScaleMode'],r['x'],r['y'],d['m_ScreenMatchMode'],d['m_MatchWidthOrHeight'])
print(f,'CanvasScalers (mode 0=constant 1=scale with screen, ref w, ref h, match):',Counter(scal.values()).most_common(6))
h=Counter(); n=0
for g,fd in texts:
    t=g2t.get(g); s=1; root=None
    while t:
        gg,p,ls=tr[t]
        if gg in mode and (p==0 or gg in scal): root=gg; break
        s*=ls; t=p
    if root is None or root not in scal: h['no scaler']+=1; continue
    m,w,hh,_,mt=scal[root]; k=1 if m==0 else 2**((1-mt)*__import__('math').log2(960/w)+mt*__import__('math').log2(544/hh))
    size=(fd['m_MaxSize'] if fd['m_BestFit'] else fd['m_FontSize'])*s*k; n+=1
    h['<8px' if size<8 else '8-10px' if size<10 else '10-12px' if size<12 else '12-16px' if size<16 else '>=16px']+=1
print('   text height on the Vita:',dict(h))
