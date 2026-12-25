# zoom.py out.png factor x0 y0 x1 y1 files...: enlarged crops side by side (fractions)
import sys
from PIL import Image
o=sys.argv[1]; f=int(sys.argv[2]); x0,y0,x1,y1=map(float,sys.argv[3:7]); im=[]
for p in sys.argv[7:]:
    a=Image.open(p).convert('RGB'); w,h=a.size; c=a.crop((int(w*x0),int(h*y0),int(w*x1),int(h*y1))); im.append(c.resize((c.width*f,c.height*f),Image.NEAREST))
W=max(i.width for i in im); H=sum(i.height+6 for i in im); s=Image.new('RGB',(W,H),(255,0,255)); y=0
for i in im: s.paste(i,(0,y)); y+=i.height+6
s.save(o)
