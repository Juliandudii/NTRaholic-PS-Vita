import sys,os,json,struct,UnityPy
from collections import Counter
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json')); env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; c=Counter(); en=Counter(); sz={}
for o in sf.objects.values():
    if o.type.name!='MonoBehaviour': continue
    r=o.get_raw_data(); k=ms.get(str(struct.unpack_from('<iq',r,16)[1]))
    if k and 'Live2D' in k[1]: c[k[2]]+=1; en[k[2]]+=bool(r[12]); sz.setdefault(k[2],[]).append(len(r))
json.dump({k:[c[k],en[k],min(sz[k]),max(sz[k])] for k in c},open(f'{S}/l2dcomp_{f}.json','w'))
