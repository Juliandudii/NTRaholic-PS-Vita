import sys,os,re,collections
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert, UnityPy
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); pat=re.compile(r'mosaic|censor|pixelat|blur|masaike|马赛克|モザイク|patch|r18|dlc',re.I)
c=collections.Counter(); hits=[]
env=UnityPy.load(*[os.path.join(G,n) for n in convert.FILES])
for a in env.assets:
    f=os.path.basename(a.name)
    for o in a.objects.values():
        t=o.type.name
        if t in('GameObject','Sprite','Texture2D','Shader','Material','AnimationClip','MonoScript','TextAsset'):
            try: n=o.peek_name() if hasattr(o,'peek_name') else o.read().m_Name
            except Exception: continue
            if n and pat.search(n): c[(f,t)]+=1; hits.append((f,t,o.path_id,n if t in('Shader','MonoScript') else re.sub(r'[A-Za-z]{4,}',lambda m:m.group(0) if pat.search(m.group(0)) else m.group(0)[0]+'*',n)[:40]))
print(dict(c)); [print(h) for h in hits[:40]]
