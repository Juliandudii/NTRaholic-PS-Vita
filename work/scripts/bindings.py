# census of what the animation clips animate: class, property hash, curve kind
import sys, os, zlib, json, UnityPy
from collections import Counter, defaultdict
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
f=sys.argv[1]; env=UnityPy.load(os.path.join(G,f)); c=Counter(); ex={}; ev=Counter(); stats=Counter(); clips=0
for sf in list(env.files.values()):
    if not hasattr(sf,'objects'): continue
    if os.path.basename(getattr(sf,'name',f))!=f: continue
    for o in sf.objects.values():
        if o.type.name!='AnimationClip': continue
        try: d=o.read_typetree()
        except Exception as e: stats['unread']+=1; continue
        clips+=1; m=d['m_MuscleClip']['m_Clip']['data']; stats['legacy']+=d['m_Legacy']; stats['streamed']+=m['m_StreamedClip']['curveCount']; stats['dense']+=m['m_DenseClip']['m_CurveCount']; stats['const']+=len(m['m_ConstantClip']['data']); stats['compressed']+=d.get('m_Compressed',0); stats['streamWords']+=len(m['m_StreamedClip']['data']); stats['denseWords']+=len(m['m_DenseClip']['m_SampleArray']); stats['legacyCurves']+=sum(len(d.get(k,[])) for k in ('m_RotationCurves','m_EulerCurves','m_PositionCurves','m_ScaleCurves','m_FloatCurves','m_PPtrCurves'))
        for b in d['m_ClipBindingConstant']['genericBindings']:
            k=(b['typeID'],b['attribute'],b['customType'],b['isPPtrCurve'],b['script']['m_PathID'] if b['typeID']==114 else 0,b['script']['m_FileID'] if b['typeID']==114 else 0); c[k]+=1; ex.setdefault(k,d['m_Name'])
        for e in d['m_Events']: ev[e['functionName']]+=1
json.dump([[list(k),v,ex[k]] for k,v in c.items()],open('/tmp/claude-0/s/686048721286/scratchpad/bind_%s.json'%f,'w')); print(f,clips,dict(stats),'events',sum(ev.values()))
