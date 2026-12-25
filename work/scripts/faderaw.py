import sys,os,json,struct,UnityPy
from collections import Counter
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json')); env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; c=Counter()
for o in sf.objects.values():
    if o.type.name!='MonoBehaviour': continue
    r=o.get_raw_data(); k=ms.get(str(struct.unpack_from('<iq',r,16)[1]))
    if k and k[2] in('CubismFadeController','CubismExpressionController'): c[k[2],len(r),r[28:].hex()]+=1
print(f); [print('  ',n,k) for k,n in c.most_common(6)]
