# colour runs of one column (or along a slanted line) of a cut-out: cols.py <name> <x or x,y,dx,dy,n> ... ; world pixels = cut-out pixels + (-3120, -1530)
import sys, numpy as np
from PIL import Image
D='/tmp/claude-0/s/686048721286/scratchpad/v2/69/cuti/'
a=np.asarray(Image.open(D+sys.argv[1]+'_cut.png'))
for q in sys.argv[2:]:
    if ',' in q:
        x,y,dx,dy,n=[float(v) for v in q.split(',')]; P=[(x+dx*i,y+dy*i) for i in range(int(n))]
    else: P=[(float(q),y-1530) for y in range(a.shape[0])]
    out=[]; last=None; start=None
    for (x,y) in P:
        i,j=int(round(y+1530)),int(round(x+3120)); c=tuple(a[i,j]) if 0<=i<a.shape[0] and 0<=j<a.shape[1] else (0,0,0,0)
        if last is None or max(abs(int(u)-int(v)) for u,v in zip(c,last))>10:
            if last is not None: out.append((start,last,cnt))
            start=(x,y); cnt=0; last=c
        cnt+=1
    out.append((start,last,cnt))
    print(sys.argv[1],q,' '.join(f"{s[0]:.0f},{s[1]:.0f}:{'%02x%02x%02x'%c[:3] if c[3]>20 else '-'}x{n}" for s,c,n in out if n>=2 or c[3]>250)[:1500])
