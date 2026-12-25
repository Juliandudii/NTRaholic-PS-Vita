# where.py <a> <b> <out>: where two pictures differ clearly; writes both cut-outs side by side (a left, b right), 4 times larger
import sys, numpy as np
from PIL import Image
A=Image.open(sys.argv[1]).convert('RGB'); B=Image.open(sys.argv[2]).convert('RGB'); a=np.asarray(A).astype(int); b=np.asarray(B).astype(int); d=np.abs(a-b).max(2)>24
ys,xs=np.nonzero(d); print('box %d..%d, %d..%d'%(xs.min(),xs.max(),ys.min(),ys.max())); g=[(d[y:y+32,x:x+32].sum(),x,y) for y in range(0,544,32) for x in range(0,960,32)]; g.sort(reverse=True); print([q for q in g[:10] if q[0]])
n,x,y=g[0]; x=max(0,min(960-120,x-44)); y=max(0,min(544-100,y-34)); o=Image.new('RGB',(970,400)); 
for i,q in enumerate((A,B)): o.paste(q.crop((x,y,x+120,y+100)).resize((480,400),0),(i*490,0))
o.save(sys.argv[3])
