import sys,os,json,struct,UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json'))
gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
env=UnityPy.load(os.path.join(G,f)); env.typetree_generator=gen; sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; c=set()
for o in sf.objects.values():
    if o.type.name!='MonoBehaviour': continue
    k=ms.get(str(struct.unpack_from('<iq',o.get_raw_data(),16)[1]),['','',''])[2]
    if k=='Text': c|=set(o.read_typetree()['m_Text'])
    elif k in('TextMeshProUGUI','TextMeshPro'): c|=set(o.read_typetree().get('m_text',''))
json.dump(''.join(sorted(c)),open(f'{S}/scenetext_{f}.json','w'),ensure_ascii=False)
