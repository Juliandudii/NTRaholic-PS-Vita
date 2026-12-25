# cmpab.py <dir> <names...>: pictures in <dir>/old and <dir>/new that belong to the named test scripts
import sys, re, numpy as np
from PIL import Image
d=sys.argv[1]
for n in sys.argv[2:]:
    for l in open('%s/%s.txt'%(d,n)):
        m=re.match(r'\d+ shot (\S+)',l)
        if not m: continue
        try: a,b=[np.asarray(Image.open('%s/%s/%s.png'%(d,w,m[1])).convert('RGB')).astype(int) for w in ('old','new')]
        except Exception as e: print(n,m[1],'missing',str(e)[:80]); continue
        q=np.abs(a-b).max(axis=2); y,x=np.nonzero(q>8); print('%-10s %-14s largest %3d, pixels off by more than 2: %d, more than 8: %d%s'%(n,m[1],q.max(),(q>2).sum(),(q>8).sum(),' in x %d-%d y %d-%d'%(x.min(),x.max(),y.min(),y.max()) if len(x) else ''))
