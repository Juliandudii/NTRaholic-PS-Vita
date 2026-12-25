"""Draws the front view of the walking figure in the manner of the small room figures: flat tones, one-pixel lines."""
import sys, numpy as np
from PIL import Image, ImageFilter
O=sys.argv[1]
HAIR,SKIN,SHIRT,SHORTS,FOOT=range(5)
TONES={HAIR:[(0,'B17A36'),(.30,'F0AC58')], SKIN:[(0,'9E7858'),(.05,'B08969'),(.60,'F3CAA9')], SHIRT:[(0,'DBD7D1'),(.40,'FFFFFF')], SHORTS:[(0,'15172D'),(.40,'393B51')], FOOT:[(0,'9E7858'),(.12,'B08969'),(.42,'F3CAA9')]}
rgbh=lambda s: np.array([int(s[i:i+2],16) for i in (0,2,4)],np.uint8)
def shrink(p,w,h,how=Image.BOX): return np.asarray(Image.fromarray(p.astype(np.float32),'F').resize((w,h),how))
def front(px,H):
    a=px[...,3]/255.; ys,xs=np.where(a>.5); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; px=px[y0:y1,x0:x1].astype(np.float32); a=a[y0:y1,x0:x1]; h,w=a.shape
    r,g,b=px[...,0],px[...,1],px[...,2]; lum=.3*r+.59*g+.11*b; yy=np.arange(h)[:,None]/h*np.ones((1,w)); sat=(px[...,:3].max(2)-px[...,:3].min(2))/np.maximum(px[...,:3].max(2),1)
    reg=np.full((h,w),SKIN); reg[(b>r*1.05)&(yy>.3)&(yy<.7)]=SHORTS; reg[(yy>.40)&(yy<.68)&(lum<95)]=SHORTS; reg[(sat<.11)&(yy<.5)&(lum>95)]=SHIRT
    reg[(yy<.20)&(b<g*.80)]=HAIR; reg[(yy<.2)&(lum<105)&(reg==SKIN)&(yy<.12)]=HAIR; reg[(yy>.84)&(sat<.16)]=FOOT; reg[yy>.915]=FOOT
    hh=H-2; ww=int(round(w*hh/h)); sm=np.stack([shrink((reg==i)*a,ww,hh) for i in range(5)]); body=shrink(a,ww,hh)>.5; lab=sm.argmax(0)
    out=np.zeros((H,ww+2,4),np.uint8)
    for i in range(5):
        m=(reg==i)&(a>.5); L=shrink(np.where(m,lum,0)*1.,ww,hh)/np.maximum(shrink(m*1.,ww,hh),1e-3); me=body&(lab==i); v=L[me]
        if not len(v): continue
        lo,hi=np.percentile(v,[2,98]); t=np.clip((L-lo)/max(hi-lo,1),0,1); col=np.zeros((hh,ww,3),np.uint8)
        for k,c in TONES[i]: col[t>=k]=rgbh(c)
        out[1:-1,1:-1,:3][me]=col[me]
    # single pixels join their neighbours
    q=out[1:-1,1:-1,:3]
    for _ in range(3):
        code=q[...,0].astype(int)<<16|q[...,1].astype(int)<<8|q[...,2]; code[~body]=-1; n=code.copy()
        for y in range(1,hh-1):
            for x in range(1,ww-1):
                if code[y,x]<0: continue
                b9=code[y-1:y+2,x-1:x+2].ravel()
                if (b9==code[y,x]).sum()<=3:
                    v,c=np.unique(b9[b9>=0],return_counts=True); n[y,x]=v[c.argmax()]
        q[body]=np.stack([n>>16&255,n>>8&255,n&255],2).astype(np.uint8)[body]
    # lines: the painting's own thin dark lines, the border between two materials, the outline
    k=h/hh; dark=np.asarray(Image.fromarray(np.where(a>.6,lum,255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))).astype(np.float32); soft=np.asarray(Image.fromarray(np.where(a>.6,lum,200).astype(np.uint8)).filter(ImageFilter.GaussianBlur(k*3))).astype(np.float32)
    line=shrink(np.clip(soft-dark,0,255),ww,hh); lim={HAIR:48,SKIN:44,SHIRT:52,SHORTS:15,FOOT:50}; ink=np.zeros((hh,ww),bool)
    for i,v in lim.items(): ink|=(lab==i)&(line>v)
    edge=np.zeros((hh,ww),bool); edge[:, :-1]|=(lab[:, :-1]!=lab[:,1:])&body[:, :-1]&body[:,1:]; edge[:-1]|=(lab[:-1]!=lab[1:])&body[:-1]&body[1:]; edge&=~(((lab==FOOT)|(lab==SKIN))&(np.arange(hh)[:,None]>.8*hh)); ink|=edge
    n=sum(np.roll(np.roll(ink,dy,0),dx,1).astype(int) for dy in (-1,0,1) for dx in (-1,0,1))-ink; ink&=n>=1
    dk={HAIR:'5A3A14',SKIN:'5E4030',SHIRT:'6E6A70',SHORTS:'090A11',FOOT:'5E4030'}
    for i,c in dk.items(): q[ink&body&(lab==i)]=rgbh(c)
    B=np.zeros((H,ww+2),bool); B[1:-1,1:-1]=body; out[B,3]=255; ring=np.zeros_like(B)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): ring|=np.roll(np.roll(B,dy,0),dx,1)
    ring&=~B; out[ring]=(0,0,0,255); return out
if __name__=='__main__':
    f=Image.fromarray(front(np.asarray(Image.open(O+'/front_src.png')),412)); f.save(O+'/front.png'); back=Image.open(O+'/back.png')
    sh=Image.new('RGB',(720,430),(196,180,140)); x=10
    for i in (back,f): sh.paste(i,(x,8),i); x+=i.width+20
    for i in (back,f): j=i.resize((i.width//2,i.height//2),Image.HAMMING); sh.paste(j,(x,100),j); x+=j.width+20
    sh.resize((1440,860),Image.NEAREST).save(O+'/cmp.png')
