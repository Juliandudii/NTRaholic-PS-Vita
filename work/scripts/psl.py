import sys,os,json,struct,UnityPy
from collections import Counter
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S=sys.argv[1:3]; ms=json.load(open(S+'/monoscripts.json'))
gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
c=Counter(); layers=Counter()
for f in sorted(os.listdir(G)):
    if not(f.startswith('level') or f.endswith('.assets')): continue
    env=UnityPy.load(os.path.join(G,f)); env.typetree_generator=gen
    sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    for o in sf.objects.values():
        if o.type.name!='MonoBehaviour': continue
        n=ms.get(str(struct.unpack_from('<iq',o.get_raw_data(),16)[1]),['','',''])[2]
        if n in('PsLayerSprite','PsLayerImage','PsGroup'):
            d=o.read_typetree(); c[(f,n,'shader=%d'%d['_blendingShader'],'mode=%s'%d['_blendModeType'],'layerhier=%s'%d.get('_layerBlendModeTypeInHierarchy'))]+=1
for k,v in sorted(c.items(),key=lambda x:-x[1]): print(v,k)
