# count script instances attached to animator states, and look for video objects, from raw object headers
import sys,os,json,struct,UnityPy
from collections import Counter
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json')); env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
c=Counter(); v=Counter()
for o in sf.objects.values():
    n=o.type.name
    if n in('VideoClip','VideoPlayer','MovieTexture'): v[n]+=1
    if n=='MonoBehaviour':
        r=o.get_raw_data(); go=struct.unpack_from('<iq',r,0)
        k=ms.get(str(struct.unpack_from('<iq',r,16)[1]))
        if k and k[0]=='Assembly-CSharp' and go[1]==0: c[k[2]]+=1
print(f,dict(v),[x for x in c.items() if x[0] in sys.argv[4].split(',')])
