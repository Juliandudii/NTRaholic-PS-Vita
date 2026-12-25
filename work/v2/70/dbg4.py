import sys
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert, os, numpy as np, pictures as pic
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip()
b=convert.backgrounds(); print(len(b),'pictures with painted backgrounds')
for (f,p),rs in b.items():
    w,h,wrap,px=convert.pixels(G,convert.FILES[f],p)
    for x,y,cw,ch in rs:
        q=px[y:y+ch,x:x+cw]; r=pic.fill(q); a,c=q[...,3].astype(int),r[...,3].astype(int); print((f,p),(w,h),'rect',(x,y,cw,ch),'see-through before %.4f %% after %.4f %%'%((a<250).mean()*100,(c<250).mean()*100),'fully clear before %.4f %%'%((a<5).mean()*100),'changed points',int((a!=c).sum()))
