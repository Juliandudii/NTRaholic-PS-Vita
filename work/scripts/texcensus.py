import sys, os, json, UnityPy
from collections import Counter, defaultdict
from UnityPy.enums import TextureFormat
G=sys.argv[1]; out=sys.argv[2]
files=[f for f in os.listdir(G) if f.endswith('.assets') or f.startswith('level')]
rows=[]
for f in files:
    env=UnityPy.load(os.path.join(G,f))
    for o in env.objects:
        if o.assets_file.name.lower()!=f.lower(): continue
        if o.type.name=='Texture2D':
            t=o.read_typetree()
            rows.append(dict(file=f,pid=o.path_id,name=t['m_Name'],w=t['m_Width'],h=t['m_Height'],fmt=TextureFormat(t['m_TextureFormat']).name,mips=t.get('m_MipCount',1),bytes=t.get('m_CompleteImageSize',0),stream=t['m_StreamData']['path'],readable=t.get('m_IsReadable'),filt=t['m_TextureSettings']['m_FilterMode'],wrap=t['m_TextureSettings'].get('m_WrapU')))
json.dump(rows,open(out,'w'),ensure_ascii=False)
print("textures",len(rows),"GPU bytes total MB",round(sum(r['bytes'] for r in rows)/1e6,1))
def tab(key,title,n=25):
    c=Counter(); b=Counter()
    for r in rows: k=key(r); c[k]+=1; b[k]+=r['bytes']
    print(f"\n== {title}")
    for k,v in sorted(b.items(),key=lambda x:-x[1])[:n]: print(f"{str(k):40s} n={c[k]:5d}  {v/1e6:9.1f} MB")
tab(lambda r:r['fmt'],'by format'); tab(lambda r:r['file'],'by file'); tab(lambda r:f"{r['w']}x{r['h']}",'by dimension',30); tab(lambda r:'mips' if r['mips']>1 else 'nomips','mipmaps'); tab(lambda r:'>2048' if max(r['w'],r['h'])>2048 else '1025-2048' if max(r['w'],r['h'])>1024 else '<=1024','max-dimension bucket')
