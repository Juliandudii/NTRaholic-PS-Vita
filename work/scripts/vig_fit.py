import sys,numpy as np
from PIL import Image
def s2l(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def l2s(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
rng=np.random.default_rng(1)
for fn in sys.argv[1:]:
    A=np.asarray(Image.open(fn).convert('RGB'))[36:508].reshape(-1,3)/255.; A=A[rng.integers(0,len(A),60000)]
    for col in ((.2264,.1034,.1602),(0,0,0)):
        f=rng.random((len(A),1))**.5; K=np.array(col)+(1-np.array(col))*f; E=l2s(s2l(A)*K); print(fn.split('/')[-1],col,' '.join('%.3f:%.2f'%(e,np.abs(A*K**e-E).max(1).mean()*255) for e in (.4545,.47,.485,.5,.515,.53,.55)))
