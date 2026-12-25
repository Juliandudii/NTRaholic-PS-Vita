# the home scene's colour grade as Unity's post-processing package calculates it (gamma project, HDR mode: contrast in LogC, saturation in linear light) and cheap approximations of it
import numpy as np, sys
from PIL import Image
def s2l(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def l2s(x): x=np.clip(x,0,None); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def grade(c,sat=1.1513,con=1.0509):
    l=s2l(c); g=.244161*np.log10(5.555556*l+.047996)+.386036; g=(g-.4135884)*con+.4135884; l=(10**((g-.386036)/.244161)-.047996)/5.555556; l=np.maximum(l,0)
    y=(l*[.2126729,.7151522,.0721750]).sum(-1,keepdims=True); return np.clip(l2s(np.maximum(y+sat*(l-y),0)),0,1)
if __name__=='__main__':
    im=np.asarray(Image.open(sys.argv[1]).convert('RGB'))/255.; o=grade(im); d=np.abs(o-im).max(2)*255; print('change of the picture: mean %.1f, 95%% below %.1f, most %.1f of 255'%(d.mean(),np.percentile(d,95),d.max()))
    r=np.random.default_rng(1).random((200000,3)); t=np.concatenate([r,im.reshape(-1,3)[::7]]); y=grade(t)
    x=t; one=np.ones((len(x),1)); lum=x@[.2126729,.7151522,.072175]
    for name,F in (('matrix',np.c_[one,x]),('matrix + squares',np.c_[one,x,x*x]),('all products',np.c_[one,x,x*x,x[:,:1]*x[:,1:2],x[:,1:2]*x[:,2:],x[:,:1]*x[:,2:]]),):
        k,*_=np.linalg.lstsq(F,y,rcond=None); e=np.abs(np.clip(F@k,0,1)-y).max(1)*255; n=len(r); print('%-18s error: random colours mean %.1f max %.1f; picture mean %.1f max %.1f'%(name,e[:n].mean(),e[:n].max(),e[n:].mean(),e[n:].max()))
