# is a fade controller with a motion list present on any object?
import sys,os,json,struct,UnityPy
from collections import Counter
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json')); env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; c=Counter()
for o in sf.objects.values():
    if o.type.name!='MonoBehaviour': continue
    r=o.get_raw_data(); k=ms.get(str(struct.unpack_from('<iq',r,16)[1]))
    if k and k[2] in('CubismFadeController','CubismFadeMotionList','CubismFadeMotionData','CubismMotionController','CubismExpressionController'):
        n=struct.unpack_from('<i',r,28)[0]; p=28+4+((n+3)&~3); ref=struct.unpack_from('<iq',r,p) if len(r)>=p+12 else None
        c[k[2],'enabled' if r[12] else 'disabled','motion list set' if k[2]=='CubismFadeController' and ref and ref[1] else '-']+=1
print(f,dict(c))
