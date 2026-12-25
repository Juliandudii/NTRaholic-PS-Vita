# cmpimg.py <a> <b>...: mean and largest difference of pictures, best match first
import sys, numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int); r=[]
for f in sys.argv[2:]:
    b=np.asarray(Image.open(f).convert('RGB')).astype(int); d=np.abs(a-b).max(2); r.append((d.mean(),(d>24).mean()*100,f.split('/')[-1]))
for m,p,f in sorted(r)[:5]: print('%s: mean difference %.2f of 255, %.2f %% of the pixels off by more than 24'%(f,m,p))
