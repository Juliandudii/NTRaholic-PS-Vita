# post-processing volumes of a level: object path, layer, active, weight, priority, profile and its settings
import sys,os,json,struct,UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S,lv=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json')); gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
env=UnityPy.load(os.path.join(G,lv)); env.typetree_generator=gen; sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
tr={};go={}
for o in sf.objects.values():
    if o.type.name in('Transform','RectTransform'): t=o.read_typetree(); tr[o.path_id]=t; go[t['m_GameObject']['m_PathID']]=o.path_id
def path(g):
    p=[]; t=go.get(g)
    while t: d=tr[t]; q=sf.objects[d['m_GameObject']['m_PathID']].read_typetree(); p.append(q['m_Name']+('' if q['m_IsActive'] else '(off)')+(' L%d'%q['m_Layer'] if not p else '')); t=d['m_Father']['m_PathID']
    return '/'.join(reversed(p))
def cls(o): return ms.get(str(struct.unpack_from('<iq',o.get_raw_data(),16)[1]),['','',''])[2]
for o in list(sf.objects.values()):
    if o.type.name!='MonoBehaviour': continue
    k=cls(o)
    if k=='PostProcessVolume':
        d=o.read_typetree(); print('VOLUME',path(d['m_GameObject']['m_PathID']),{x:d[x] for x in('m_Enabled','isGlobal','weight','priority','sharedProfile')})
    elif k=='PostProcessLayer': d=o.read_typetree(); print('LAYER',path(d['m_GameObject']['m_PathID']),d['m_Enabled'],bin(d['volumeLayer']['m_Bits']))
    elif k=='ColorGrading': d=o.read_typetree(); print('GRADE',o.path_id,'active',d['active'],'enabled',d['enabled'],'sat',d['saturation'],'con',d['contrast'],{x:v for x,v in d.items() if isinstance(v,dict) and v.get('overrideState') and x not in('saturation','contrast','enabled')})
