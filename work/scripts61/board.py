# board.py <out.png> <title> "<label>:<picture>:x,y,w,h" ... / ... : labelled pictures in rows of equal height, every row as wide as the board
import sys, glob
from PIL import Image, ImageDraw, ImageFont
out, title, rest = sys.argv[1], sys.argv[2], sys.argv[3:]; rows=[[]]
for a in rest:
    if a=='/': rows.append([])
    else:
        l,p,c=a.rsplit(':',2); x,y,w,h=map(int,c.split(',')); rows[-1].append((l,Image.open(p).convert('RGB').crop((x,y,x+w,y+h))))
F=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSans-Bold' in f or 'LiberationSans-Bold.' in f]
big=ImageFont.truetype(F[0],36); mid=ImageFont.truetype(F[0],24); g=24; W=1640; H=96; plan=[]
for r in rows:
    h=int((W-g*(len(r)+1))/sum(i.width/i.height for _,i in r)); plan.append(h); H+=h+62
o=Image.new('RGB',(W,H),(27,10,24)); d=ImageDraw.Draw(o); d.text((g,26),title,font=big,fill=(255,239,247)); y=92
for r,h in zip(rows,plan):
    x=g
    for l,i in r: w=int(h*i.width/i.height); d.text((x,y),l,font=mid,fill=(255,201,77)); o.paste(i.resize((w,h),Image.LANCZOS),(x,y+36)); x+=w+g
    y+=h+62
o.save(out,optimize=True); print(o.size)
