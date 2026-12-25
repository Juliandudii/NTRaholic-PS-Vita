import sys, os, json, UnityPy
from collections import Counter, defaultdict
G=sys.argv[1]
aud=json.load(open('audio.json'))
from UnityPy.enums import AudioCompressionFormat
c=Counter();b=Counter();sec=Counter()
for k,v in aud.items():
    key=(AudioCompressionFormat(v['fmt']).name,{0:'DecompressOnLoad',1:'CompressedInMemory',2:'Streaming'}[v['load']],v['ch'],v['hz']); c[key]+=1;b[key]+=v['size'];sec[key]+=v['len']
print("audio clips",len(aud),"total MB",round(sum(v['size'] for v in aud.values())/1e6,1),"hours",round(sum(v['len'] for v in aud.values())/3600,2))
for k,n in c.most_common(): print(f"  {k}: n={n} {b[k]/1e6:.1f}MB {sec[k]/60:.1f}min  pcm16={sec[k]*k[2]*k[3]*2/1e6:.0f}MB")
print("longest:",[(v['name'],round(v['len'])) for v in sorted(aud.values(),key=lambda v:-v['len'])[:12]])
print("\nSHADERS")
sh=[]
for f in ['resources.assets','sharedassets0.assets','sharedassets2.assets','sharedassets6.assets','sharedassets7.assets']:
    env=UnityPy.load(os.path.join(G,f))
    for o in env.objects:
        if o.assets_file.name.lower()!=f: continue
        if o.type.name=='Shader':
            t=o.read_typetree(); print(f"  {f:22s} {t['m_ParsedForm']['m_Name']}")
        elif o.type.name=='Font':
            t=o.read_typetree(); print(f"  FONT {f} {t['m_Name']} data={len(t.get('m_FontData',b''))/1e6:.2f}MB size={t.get('m_FontSize')} names={t.get('m_FontNames')}")
        elif o.type.name=='RenderTexture':
            t=o.read_typetree(); print(f"  RT {f} {t['m_Name']} {t['m_Width']}x{t['m_Height']} fmt={t.get('m_ColorFormat')} depth={t.get('m_DepthFormat')} aa={t.get('m_AntiAliasing')}")
