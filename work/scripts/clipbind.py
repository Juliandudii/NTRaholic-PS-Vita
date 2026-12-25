# Which script classes animation clips drive, and whether any clip drives something under a model's Drawables.
import sys,os,json,zlib,UnityPy
from collections import Counter
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json'))
env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
ext=[os.path.basename(e.path) for e in sf.externals]; c=Counter(); clips=Counter(); hit=0; n=0; t=Counter()
names=set()
for lv in ('level0','level2','level7','resources.assets'):
    p=f'{S}/drawnames_{lv}.json'
    if os.path.exists(p): names|=set(json.load(open(p)))
crc={zlib.crc32(('Drawables/'+x).encode()) for x in names}|{zlib.crc32(b'Drawables')}
for o in sf.objects.values():
    if o.type.name!='AnimationClip': continue
    n+=1; d=o.read_typetree(); seen=set()
    for b in d['m_ClipBindingConstant']['genericBindings']:
        k=b['typeID']
        if k==114:
            s=b['script']; k=ms.get(str(s['m_PathID']),['','','?'])[2]
        t[k]+=1; seen.add(k); hit+=(b['path'] in crc)
    for k in seen: clips[k]+=1
print(f,'clips',n,'bindings into Drawables',hit,'names tested',len(names)); print('   bindings',dict(t.most_common(18))); print('   clips   ',dict(clips.most_common(18)))
