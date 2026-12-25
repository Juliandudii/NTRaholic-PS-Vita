import sys, numpy as np
from PIL import Image
for f in sys.argv[1:]:
    try: a=np.asarray(Image.open(f).convert('L')); print(f.split('/')[-1],'mean',a.mean().round(1),'black',(a<4).mean().round(3))
    except OSError: print(f.split('/')[-1],'missing')
