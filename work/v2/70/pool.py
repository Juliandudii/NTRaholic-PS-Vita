import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
S='/tmp/claude-0/s/686048721286/scratchpad'; im=Image.open(S+'/v2/69/cuti/p_cut.png').convert('RGBA'); W,H=im.size
# scene pixel = cut-out pixel + (-3120,-1530); scene px = 712 + (x-y)*1.93, py = -234.4 + (x+y)*.965 - z*2.36
X=np.arange(W)-3120; Y=np.arange(H)-1530; gx,gy=np.meshgrid(X,Y); x=(gx-712)/1.93; y=(gy+234.4-0)/.965
# the game's formula: y of the unit is up; py = -Y*100 ; pool(): y=((8.56 + Yv)*100-607.5)/.965 with Yv = down in units, world py = scene py + 856
y=((gy+856)-607.5)/.965-0; a=(y+x)/2; b=(y-x)/2
m=(a>737)&(a<1097)&(((b>968)&(b<1320))|((b>1466)&(b<1798)))
ys,xs=np.nonzero(m); print('box of the water in cut-out pixels',xs.min(),ys.min(),xs.max(),ys.max())
box=(xs.min()-60,ys.min()-120,xs.max()+60,ys.max()+60); c=np.asarray(im.crop(box)).copy(); mm=m[box[1]:box[3],box[0]:box[2]]; c[...,3]=255; c[mm,0]=(c[mm,0].astype(int)*2+255)//3; c[mm,2]=(c[mm,2].astype(int)*2+255)//3; Image.fromarray(c).convert('RGB').save(S+'/v2/70/pool.png'); print(c.shape,box)
