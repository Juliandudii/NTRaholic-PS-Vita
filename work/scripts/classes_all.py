import os, sys, UnityPy
from collections import Counter, defaultdict
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip(); tot=Counter(); where=defaultdict(set); size=Counter()
for f in sorted(os.listdir(G))+['Resources/unity_builtin_extra','Resources/unity default resources']:
    p=os.path.join(G,f)
    if not os.path.isfile(p) or f.endswith(('.resS','.resource','.json','.info','.config')): continue
    env=UnityPy.load(p); sf=[x for x in env.files.values() if hasattr(x,'objects')]
    if not sf: continue
    for o in sf[0].objects.values(): k=(o.class_id if hasattr(o,'class_id') else int(o.type),o.type.name); tot[k]+=1; where[k].add(f.replace('.assets','').replace('sharedassets','sa').replace('level','L')); size[k]+=o.byte_size
for (i,n),c in sorted(tot.items()): print(i,n,c,f'{size[(i,n)]/1e6:.2f}MB',' '.join(sorted(where[(i,n)])))
