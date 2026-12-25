# Every shader in the build: passes, GrabPass use, keywords; and which materials and renderers use it.
import sys,os,json,UnityPy
from collections import Counter,defaultdict
G,S=sys.argv[1:3]
files=[f for f in sorted(os.listdir(G)) if f.startswith('level') or f.endswith('.assets')]
sh={}; mats={}; use=Counter(); sfs={}
for f in files:
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; sfs[f.lower()]=sf
def res(f,p):
    if p['m_PathID']==0: return None
    return (f,p['m_PathID']) if p['m_FileID']==0 else (os.path.basename(sfs[f].externals[p['m_FileID']-1].path).lower(),p['m_PathID'])
for f,sf in sfs.items():
    for o in sf.objects.values():
        n=o.type.name
        if n=='Shader':
            d=o.read_typetree(); pf=d['m_ParsedForm']; ps=[]
            for ss in pf['m_SubShaders']:
                for p in ss['m_Passes']: ps.append((p['m_Type'],p['m_State']['m_Name'] or p.get('m_Name') or '',p.get('m_TextureName','')))
            sh[(f,o.path_id)]=dict(name=pf['m_Name'],passes=len(ps),grab=sum(1 for p in ps if p[0]==2),nsub=len(pf['m_SubShaders']))
        elif n=='Material':
            d=o.read_typetree(); mats[(f,o.path_id)]=dict(name=d['m_Name'],shader=res(f,d['m_Shader']),kw=d.get('m_ShaderKeywords',''))
        elif n in('SpriteRenderer','ParticleSystemRenderer','MeshRenderer','SpriteMask','SkinnedMeshRenderer','LineRenderer','TrailRenderer'):
            for m in o.read_typetree()['m_Materials']:
                k=res(f,m)
                if k: use[k]+=1
name=lambda k:sh[k]['name'] if k in sh else (f'builtin:{k[0]}:{k[1]}' if k else 'none')
byname=defaultdict(lambda:[0,0,Counter()])
for k,m in mats.items():
    b=byname[name(m['shader'])]; b[0]+=1; b[1]+=use.get(k,0); b[2][m['kw']]+=1
for k,n in use.items():
    if k not in mats: b=byname[f'builtin-material:{k[0]}:{k[1]}']; b[1]+=n
info={v['name']:v for v in sh.values()}
print('shaders in build',len(sh),'distinct names',len(info),'materials',len(mats))
print(f"{'materials':>9s} {'renderers':>9s} {'pass':>4s} {'grab':>4s} shader | keywords")
for n,(a,b,kw) in sorted(byname.items(),key=lambda x:(-x[1][1],-x[1][0])):
    i=info.get(n,{}); print(f"{a:9d} {b:9d} {i.get('passes','-'):>4} {i.get('grab','-'):>4} {n} | {dict(kw.most_common(4))}")
json.dump(dict(shaders=[v for v in sh.values()],use={n:[a,b,dict(k)] for n,(a,b,k) in byname.items()}),open(S+'/shaders.json','w'),ensure_ascii=False)
un=[v['name'] for v in sh.values() if v['name'] not in byname]; print('\nshaders with no material:',len(un),un[:60])
