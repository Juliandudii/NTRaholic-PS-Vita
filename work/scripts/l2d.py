import sys, os, json, struct, UnityPy
from collections import Counter, defaultdict
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G=sys.argv[1]
gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
env=UnityPy.load(os.path.join(G,'resources.assets')); env.typetree_generator=gen
sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
ms=json.load(open('monoscripts.json'))
ext=[os.path.basename(e.path).lower() for e in sf.externals]
os.makedirs('moc3',exist_ok=True)
def cls(o):
    f,p=struct.unpack_from('<iq',o.get_raw_data(),16)
    return ms.get(str(p),[None,None,'?'])[2] if f and ext[f-1]=='globalgamemanagers.assets' else '?'
n=0
for o in sf.objects.values():
    if o.type.name!='MonoBehaviour': continue
    c=cls(o)
    if c=='CubismMoc':
        t=o.read_typetree(); b=bytes(t['_bytes']); n+=1
        open(f"moc3/{o.path_id}_{t['m_Name']}.moc3",'wb').write(b)
        ver=b[4]
        off=struct.unpack_from('<160I',b,0x40)
        # count info table is the first section
        ci=struct.unpack_from('<23I',b,off[0])
        names=['parts','deformers','warpDef','rotDef','artMeshes','params','partKF','warpKF','rotKF','artMeshKF','keyformPos','paramBindIdx','keyformBind','paramBind','keys','uvs','posIdx','drawableMasks','drawOrderGroups','drawOrderGroupObj','glue','glueInfo','glueKF']
        d=dict(zip(names,ci))
        cw=struct.unpack_from('<5f',b,off[1])
        print(f"{t['m_Name'][:34]:34s} id={o.path_id} ver={ver} {len(b)/1e6:.2f}MB canvas={cw[3]:.0f}x{cw[4]:.0f} parts={d['parts']} meshes={d['artMeshes']} deformers={d['deformers']} params={d['params']} verts={d['uvs']//2} tris={d['posIdx']//3} masks={d['drawableMasks']} glue={d['glue']}")
print('mocs',n)
