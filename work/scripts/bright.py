import sys
from PIL import Image
import numpy as np
prev=None
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB')).astype(int); d='' if prev is None else ' change %.2f, %d px over 8'%(abs(a-prev).mean(),(abs(a-prev).max(2)>8).sum()); print(f.split('/')[-1],a.shape,'mean %.2f max %d'%(a.mean(),a.max()),'dark px %.3f'%((a.max(2)<8).mean()),d); prev=a
