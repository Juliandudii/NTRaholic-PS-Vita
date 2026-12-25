import sys,numpy as np
from PIL import Image
A=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); B=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float); H,W=A.shape[:2]
col=np.array((.2264,.1034,.1602)); I=.52; S=.49
yy,xx=np.mgrid[0:H,0:W]
def K(y0,h,e,I=I,S=S):
    u=(xx+.5)/W; w=(yy+.5-y0)/h; dx=np.clip(np.abs(u-.5)*I*3,0,1); dy=np.clip(np.abs(w-.5)*I*3,0,1); f=np.clip(1-dx*dx-dy*dy,0,1)**(S*5); return (col+(1-col)*f[...,None])**e
m=np.zeros((H,W),bool); m[60:500,20:420]=True  # part of the picture without interface
for y0,h in ((2,540),(0,544),(36,472)):
    for e in (.4545,.5,.55): E=A*K(y0,h,e); d=np.abs(E-B).max(2)[m]; print(y0,h,e,'mean %.2f 99%% %.1f'%(d.mean(),np.percentile(d,99)))
r=(B[250,::60].sum(1)+1)/(A[250,::60].sum(1)+1); print('row 250 ratio',np.round(r,3)); print('model        ',np.round((K(2,540,.4545)[250,::60]).mean(1),3))
