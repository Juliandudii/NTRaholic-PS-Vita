"""beforeafter.py <out.png> <width> then rows: caption|file|x0,y0,x1,y1 ... ; '/' starts a new row. Pictures of one row get the same height."""
import sys; from PIL import Image, ImageDraw, ImageFont
out,W=sys.argv[1],int(sys.argv[2]); rows=[[]]
for a in sys.argv[3:]:
    if a=='/': rows.append([]); continue
    rows[-1].append(a.split('|'))
F=ImageFont.truetype('/home/user/ntraholic-vita-port/port/fonts/PortSans-Bold.ttf',22); G=12; done=[]
for r in rows:
    ims=[]
    for cap,f,c in r:
        im=Image.open(f).convert('RGB'); im=im if c=='-' else im.crop([int(v) for v in c.split(',')]); ims.append((cap,im))
    h=(W-G*(len(ims)+1))/sum(i.width/i.height for _,i in ims); done.append([(cap,i.resize((round(i.width/i.height*h),round(h)),Image.LANCZOS if h<i.height*2 else Image.NEAREST)) for cap,i in ims])
H=sum(r[0][1].height+34+G for r in done)+G; o=Image.new('RGB',(W,H),(30,27,42)); d=ImageDraw.Draw(o); y=G
for r in done:
    x=G
    for cap,i in r: d.text((x+2,y+2),cap,font=F,fill=(255,255,255)); o.paste(i,(x,y+34)); x+=i.width+G
    y+=r[0][1].height+34+G
o.save(out); print(o.size)
