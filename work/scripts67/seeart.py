# seeart.py <out.png> <module.name>...: drawings enlarged on a grey ground with a frame around their canvas
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import outdoors, goods, props, tabletop, games, numpy as np
from PIL import Image, ImageDraw
W=1800; o=Image.new('RGB',(W,2200),(70,80,100)); d=ImageDraw.Draw(o); x=y=12; row=0
for q in sys.argv[2:]:
    m,n=q.split('.'); s=getattr(sys.modules[m],'JOBS')[n](); i=s.image() if hasattr(s,'image') else s.drawn(1.0); k=max(1,min(8,int(260/max(i.size)))); i=i.resize((i.width*k,i.height*k),0)
    if x+i.width+12>W: x=12; y+=row+34; row=0
    d.rectangle((x-1,y-1,x+i.width,y+i.height),outline=(255,0,255)); o.paste(i,(x,y),i); d.text((x,y+i.height+3),n,fill=(255,255,255)); x+=i.width+16; row=max(row,i.height)
o.crop((0,0,W,y+row+34)).save(sys.argv[1])
