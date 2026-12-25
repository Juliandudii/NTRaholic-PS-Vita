"""abpair.py <out.png> <folder of shotsall> <script:shot>...: the differing area of both pictures side by side"""
import sys
import numpy as np
from PIL import Image, ImageDraw
out,o=sys.argv[1:3]; rows=[]
for q in sys.argv[3:]:
    n,s=q.split(':'); a,b=[Image.open('%s/%s.%s/%s.png'%(o,n,k,s)).convert('RGB') for k in 'AB']; d=abs(np.asarray(a).astype(int)-np.asarray(b).astype(int)).max(axis=2)>24; ys,xs=np.where(d); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; print(q,'box',x0,y0,x1,y1,'points',d.sum()); m=14; c=(max(0,x0-m),max(0,y0-m),min(960,x1+m),min(a.size[1],y1+m)); z=min(2,460/(c[2]-c[0]),230/(c[3]-c[1])); w,h=int((c[2]-c[0])*z),int((c[3]-c[1])*z); r=Image.new('RGB',(960,h+16),(30,20,30)); r.paste(a.crop(c).resize((w,h)),(4,14)); r.paste(b.crop(c).resize((w,h)),(484,14)); ImageDraw.Draw(r).text((4,1),q+'  before | now',fill=(255,255,255)); rows.append(r)
H=sum(r.size[1] for r in rows); m=Image.new('RGB',(960,H)); y=0
for r in rows: m.paste(r,(0,y)); y+=r.size[1]
m.save(out)
