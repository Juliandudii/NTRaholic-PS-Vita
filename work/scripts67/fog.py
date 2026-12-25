import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); import props; from PIL import Image; import numpy as np
T='/tmp/claude-0/s/686048721286/scratchpad/v2/67/t/'; get=lambda n: props.JOBS[n]().image().convert('RGBA')
def lay(base,n,x,y,a,tint=(255,255,255)):
    p=np.asarray(get(n)).astype(float); h,w=p.shape[:2]; H,W=base.shape[:2]; x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    q=p[y0-y:y1-y,x0-x:x1-x]; al=q[...,3:]/255*a; base[y0:y1,x0:x1]=base[y0:y1,x0:x1]*(1-al)+q[...,:3]*np.array(tint)/255*al
out=[]
for f,tint,a in (('k1_street.png',(176,184,206),.3),('k1_balc.png',(255,255,255),.42)):
    b=np.asarray(Image.open(T+f).convert('RGB')).astype(float).copy(); b=b*(.9)+np.array((0xC9,0xD3,0xE4))*np.array(tint)/255*.1
    for n,x,y in (('bank0',-120,-40),('bank1',420,20),('bank2',560,330),('bank0',90,300),('bank1',-200,250),('bank2',300,-190)): lay(b,n,x,y,a,tint)
    out.append(b)
b=np.asarray(Image.open(T+'r1_a.png').convert('RGB')).astype(float).copy()
for n,x,y in (('row0',-60,330),('row1',380,150),('row1',-240,60),('row0',300,430)): lay(b,n,x,y,.38)
for x,a in ((560,.34),(650,.36),(760,.4)): lay(b,'wall',x,-4,a)
out.append(b); w=Image.new('RGB',(960*2+10,544*2+10)); [w.paste(Image.fromarray(o.clip(0,255).astype('uint8')),(i%2*970,i//2*554)) for i,o in enumerate(out)]; w.save(T+'fog.png')
