import sys, time; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art')
import numpy as np, block, land, redraw
t=block.tones(); a=time.time(); p=block.draw((-100,-600,1100,600),1.0,False,t); print('draw',round(time.time()-a,2),p.px.shape)
for n in (256,512,1024):
    q=p.px[100:100+n,60:60+n]; a=time.time(); r=land.shrunk(q,t,n,n,0); b=time.time(); r=land.shrunk(q,t,round(n*.444),round(n*.444),0); c=time.time(); print(n,'tones',len(np.unique(q)),'at 1.0:',round(b-a,2),'s; at .444:',round(c-b,2),'s; per million points',round((b-a)/n/n*1e6,2))
import cProfile,pstats
q=p.px[100:612,60:572]; pr=cProfile.Profile(); pr.enable(); land.shrunk(q,t,512,512,0); pr.disable(); s=pstats.Stats(pr); s.sort_stats('tottime').print_stats(14)
