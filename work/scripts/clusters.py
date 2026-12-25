import sys
from PIL import Image
import numpy as np
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int); b=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(int); d=np.abs(a-b).max(2); t=int(sys.argv[3]) if len(sys.argv)>3 else 8
g=40; H,W=d.shape
for y in range(0,H,g):
    r=''
    for x in range(0,W,g):
        n=int((d[y:y+g,x:x+g]>t).sum()); r+='%5d'%n if n else '    .'
    print('%3d'%y,r)
