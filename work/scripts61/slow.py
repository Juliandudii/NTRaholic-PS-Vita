import sys, time; sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import numpy as np, convert as c, pictures as pic, redraw
S='/tmp/claude-0/s/686048721286/scratchpad/'; G=open(S+'G.txt').read().strip(); T=c.sizes()
for a in sys.argv[1:]:
    f,p=map(int,a.split(',')); w,h,wrap,px=c.pixels(G,c.FILES[f],p)
    for o,n,rates,fl,x,y,cw,ch in T[f,p][:1]:
        q=pic.premultiply(pic.surroundings(px,x,y,cw or w,ch or h)); t=time.time(); col,rank,lost=redraw._colours(q); t1=time.time()-t; n=0 if rank is None else sum(int((rank[:,1:]>=k).__ne__(rank[:,:-1]>=k).sum()+((rank[1:]>=k)!=(rank[:-1]>=k)).sum()) for k in range(1,len(col)))
        print(a,c.FILES[f],(w,h),(cw,ch),'rates',rates,'flags',fl,'colours',None if col is None else len(col),'lost %.4f'%lost,'%.1f s'%t1,'borders',n,'per pixel %.2f'%(n/q[:,:,0].size),flush=True)
