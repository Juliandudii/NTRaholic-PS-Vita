# compare.py <out.png> <title> <label:picture:x,y,w,h> ...  (rows separated by "/"): labelled, enlarged crops without smoothing
import sys, glob
from PIL import Image, ImageDraw, ImageFont
out, title, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
rows=[[]]
for a in rest:
    if a=='/': rows.append([])
    else:
        l,p,c=a.rsplit(':',2); x,y,w,h=map(int,c.split(',')); rows[-1].append((l,Image.open(p).convert('RGB').crop((x,y,x+w,y+h))))
F=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSans-Bold' in f or 'LiberationSans-Bold.' in f]
big=ImageFont.truetype(F[0],34); mid=ImageFont.truetype(F[0],24)
CW=620; g=24; W=g+max(len(r) for r in rows)*(CW+g); H=90
hs=[]
for r in rows:
    k=[CW/i.width for _,i in r]; h=max(int(i.height*q) for (_,i),q in zip(r,k)); hs.append(h); H+=h+60
o=Image.new('RGB',(W,H),(27,10,24)); d=ImageDraw.Draw(o); d.text((g,24),title,font=big,fill=(255,239,247)); y=90
for r,h in zip(rows,hs):
    x=g
    for l,i in r:
        d.text((x,y),l,font=mid,fill=(255,201,77)); n=max(1,round(CW/i.width)); j=i.resize((i.width*n,i.height*n),0) if n>1 else i; j=j.resize((CW,int(i.height*CW/i.width)),Image.LANCZOS); o.paste(j,(x,y+36)); x+=CW+g
    y+=h+60
o.save(out)
