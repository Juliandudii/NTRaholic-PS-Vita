import sys, numpy as np
from PIL import Image, ImageFilter
O=sys.argv[1]; src=Image.open(O+'/front_src.png'); a=np.asarray(src).astype(np.float32); al=a[...,3]/255
ys,xs=np.where(al>.5); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; a=a[y0:y1,x0:x1]; al=al[y0:y1,x0:x1]; print('box',x0,x1,y0,y1)
def small(H, colours=16, line=.55):
    h,w=al.shape; k=h/(H-2); W=int(round(w/k)); pm=np.dstack([a[...,i]*al for i in range(3)]+[al*255])
    sm=np.dstack([np.asarray(Image.fromarray(pm[...,i]).resize((W,H-2),Image.BOX)) for i in range(4)]); A=sm[...,3]/255; rgb=sm[...,:3]/np.maximum(A[...,None],1e-3)
    lum=(a[...,:3]*[.3,.59,.11]).sum(2); lum=np.where(al>.6,lum,255); r=int(k*.9)|1; dark=np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.MinFilter(r))).astype(np.float32); dark=np.asarray(Image.fromarray(dark).resize((W,H-2),Image.BOX)) # the thin lines of the painting survive the shrinking
    l=(rgb*[.3,.59,.11]).sum(2); d=np.clip((l-dark-26)/70,0,1)*line; rgb=rgb*(1-d[...,None])+np.array([38,22,30])*d[...,None]
    m=A>.5; px=rgb[m]; rng=np.random.default_rng(1); w8=np.array([.8,1.1,.7]); c=px[rng.choice(len(px),colours,False)]
    for _ in range(40):
        q=((px[:,None]-c[None])*w8); i=(q*q).sum(2).argmin(1); c=np.array([px[i==j].mean(0) if (i==j).any() else px[rng.integers(len(px))] for j in range(colours)])
    lab=np.full(m.shape,-1); lab[m]=i
    for _ in range(2): # single pixels join what is around them
        n=lab.copy(); H2,W2=lab.shape
        for y in range(1,H2-1):
            for x in range(1,W2-1):
                if lab[y,x]<0: continue
                b=lab[y-1:y+2,x-1:x+2].ravel(); same=(b==lab[y,x]).sum()
                if same<=2:
                    v,cn=np.unique(b[b>=0],return_counts=True); n[y,x]=v[cn.argmax()]
        lab=n
    out=np.zeros((H,W+2,4),np.uint8); body=np.zeros((H,W+2),bool); body[1:-1,1:-1]=m; col=np.zeros((H-2,W,3)); col[m]=c[lab[m]]; out[1:-1,1:-1,:3]=col; out[body,3]=255
    ring=np.zeros_like(body)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): ring|=np.roll(np.roll(body,dy,0),dx,1)
    ring&=~body; out[ring]=(14,8,14,255); return Image.fromarray(out)
back=Image.open(O+'/back.png'); f=small(412); f.save(O+'/front_small.png'); print(f.size,back.size)
sh=Image.new('RGB',(900,430),(196,180,140)); x=10
for i in (back,f,Image.open(O+'/front_src.png').resize((int(892*412/2048),412),Image.LANCZOS)): sh.paste(i,(x,8),i); x+=i.width+30
for i in (back,f): j=i.resize((i.width//2,i.height//2),Image.HAMMING); sh.paste(j,(x,100),j); x+=j.width+20
sh.resize((1800,860),Image.NEAREST).save(O+'/cmp.png')
