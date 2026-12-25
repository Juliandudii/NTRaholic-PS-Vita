import numpy as np
from PIL import Image
rng=np.random.default_rng
def smooth(n,step,r,lo=-1,hi=1):
    k=int(n/step)+3; v=r.uniform(lo,hi,k); x=np.arange(n)/step; i=x.astype(int); f=x-i; f=f*f*(3-2*f); return v[i]*(1-f)+v[i+1]*f
def stroke(L,H,seed,ss=3,dry=.55,taper=10,start=18,wob=3.0,lean=0.0):
    """one dry brush stroke from left to right; coverage 0..1 at L x H"""
    r=rng(seed); l,h=L*ss,H*ss; out=np.zeros((h,l),np.float32); x=np.arange(l)/l
    top=(taper*.35+wob+smooth(l,l/5,r)*wob+smooth(l,l/23,r)*wob*.35)*ss; bot=h-(taper*.35+wob+smooth(l,l/4,r)*wob+smooth(l,l/19,r)*wob*.35)*ss
    ink=smooth(h,5*ss,r,-.22,.22)+smooth(h,1.4*ss,r,-.26,.26)          # how much paint each bristle carries
    x0=(start*.45+smooth(h,h/3.2,r)*start*.35+smooth(h,2.2*ss,r)*start*.14)*ss
    x1=l-(start*.8+smooth(h,h/2.6,r)*start*.8+smooth(h,1.6*ss,r)*start*.55)*ss
    for y in range(h):
        n=smooth(l,46*ss,r)*.16+smooth(l,13*ss,r)*.10
        a=1.0+ink[y]+n-dry*np.clip((x-.42)/.58,0,1)**1.7
        c=np.clip((a-.50)*9,0,1)
        e=np.clip(np.minimum(np.arange(l)-x0[y],x1[y]-np.arange(l))/(1.5*ss),0,1)
        v=np.clip(np.minimum(y-top,bot-y)/ss+.5,0,1)
        out[y]=c*e*v
    return out.reshape(H,ss,L,ss).mean((1,3))
if __name__=='__main__':
    W,Hh=960,540; bg=np.zeros((Hh,W,3),np.float32)+np.array([92,70,84]); ink=np.array([27,10,24.]); pink=np.array([255,47,176.])
    def put(m,x,y,c):
        h,w=m.shape; bg[y:y+h,x:x+w]=bg[y:y+h,x:x+w]*(1-m[...,None])+c*m[...,None]
    bg[:, :250]=ink
    y=-6
    for i,(hh,ln) in enumerate(((150,250),(140,205),(160,238),(150,190))):
        m=stroke(ln,hh,11+i,dry=.62,start=34); yy=max(0,y); m=m[yy-y:]; m=m[:Hh-yy]; put(m,170,yy,ink); y+=hh-14
    put(stroke(300,58,3),24,200,pink); put(stroke(230,30,5,start=12),420,40,pink); put(stroke(420,74,9),430,200,pink); put(stroke(420,14,21,start=9,wob=1,taper=2),430,330,pink)
    Image.fromarray(bg.clip(0,255).astype(np.uint8)).save('/tmp/claude-0/s/686048721286/scratchpad/v2/ui/brush.png')
