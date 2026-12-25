# Interface of the shaders that need a hand-written Cg version: properties, blend state, constants and textures per stage and keyword set.
import sys,os,csv,UnityPy
from collections import defaultdict
G,O=sys.argv[1:3]; want=('Live2D Cubism/Unlit','Live2D Cubism/Mask','Spine/Skeleton','PluginMaster/PsBlendModeSimple','PluginMaster/PsBlendModeAccurate','Mobile/Unlit (Supports Lightmap)')
BL='Zero One DstColor SrcColor OneMinusDstColor SrcAlpha OneMinusSrcColor DstAlpha OneMinusDstAlpha SrcAlphaSaturate OneMinusSrcAlpha'.split()
seen=set();rows=[]
def val(x): return f"[{x['name']}]" if x.get('name') and x['name']!='<noninit>' else BL[int(x['val'])] if 0<=int(x['val'])<len(BL) else str(x['val'])
for f in sorted(os.listdir(G)):
    if not (f.endswith('.assets') or f=='globalgamemanagers.assets'): continue
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    for o in sf.objects.values():
        if o.type.name!='Shader': continue
        p=o.read_typetree()['m_ParsedForm']; n=p['m_Name']
        if n not in want or n in seen: continue
        seen.add(n)
        for q in p['m_PropInfo']['m_Props']: rows.append([n,'','property',q['m_Name'],{0:'Color',1:'Vector',2:'Float',3:'Range',4:'Texture'}.get(q['m_Type'],q['m_Type']),' '.join(f'{q[k]:g}' for k in('m_DefValue[0]','m_DefValue[1]','m_DefValue[2]','m_DefValue[3]')) if q['m_Type']!=4 else q['m_DefTexture']['m_DefaultName']])
        for si,s in enumerate(p['m_SubShaders']):
            for pi,ps in enumerate(s['m_Passes']):
                if ps.get('m_Type')==1 or ps.get('m_UseName'): rows.append([n,pi,'pass','UsePass '+str(ps.get('m_UseName')),'','']); continue
                if ps.get('m_Type')==2: rows.append([n,pi,'pass','GrabPass '+str(ps.get('m_TextureName')),'','']); continue
                st=ps['m_State']; b=st['rtBlend0']; rows.append([n,pi,'state','blend',f"{val(b['srcBlend'])} {val(b['destBlend'])}, alpha {val(b['srcBlendAlpha'])} {val(b['destBlendAlpha'])}",f"op {val(b['blendOp']) if b['blendOp'].get('name') not in(None,'','<noninit>') else {0:'Add',1:'Subtract',2:'ReverseSubtract',3:'Min',4:'Max'}.get(int(b['blendOp']['val']),b['blendOp']['val'])}, cull {val(st['culling']) if st['culling'].get('name') not in(None,'','<noninit>') else {0:'Off',1:'Front',2:'Back'}.get(int(st['culling']['val']))}, zwrite {int(st['zWrite']['val'])}, pass name '{st['m_Name']}'"])
                nm={v:k for k,v in (ps['m_NameIndices'] if isinstance(ps['m_NameIndices'],list) else ps['m_NameIndices'].items())}
                kwn=p.get('m_KeywordNames') or []
                acc=defaultdict(set)
                for stage,key in(('vertex','progVertex'),('fragment','progFragment')):
                    for sp in ps[key]['m_SubPrograms']:
                        kw=[nm.get(i,str(i)) for i in list(sp.get('m_GlobalKeywordIndices') or [])+list(sp.get('m_LocalKeywordIndices') or [])]; kw=' '.join(sorted(k for k in kw if 'STEREO' not in k and 'INSTANC' not in k)) or '-'
                        for grp,ty in(('m_VectorParams','float'),('m_MatrixParams','matrix')):
                            for x in sp.get(grp,[]): acc[(stage,nm.get(x['m_NameIndex'],'?'),ty+(str(x.get('m_Dim','')) if ty=='float' else ''))].add(kw)
                        for cb in sp.get('m_ConstantBuffers',[]):
                            for grp,ty in(('m_VectorParams','float'),('m_MatrixParams','matrix')):
                                for x in cb.get(grp,[]): acc[(stage,nm.get(x['m_NameIndex'],'?'),ty+(str(x.get('m_Dim','')) if ty=='float' else ''))].add(kw)
                        for x in sp.get('m_TextureParams',[]): acc[(stage,nm.get(x['m_NameIndex'],'?'),'texture')].add(kw)
                for (stage,name,ty),k in sorted(acc.items()): rows.append([n,pi,stage,name,ty,' | '.join(sorted(k)[:6])])
with open(O+'/data/shader_interfaces.csv','w',newline='') as fh: csv.writer(fh).writerows([['shader','pass','kind','name','type_or_blend','default_or_keywords']]+rows)
print('found',sorted(seen),'rows',len(rows))
