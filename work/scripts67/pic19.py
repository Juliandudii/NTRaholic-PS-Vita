import sys; from PIL import Image, ImageDraw, ImageFont
T=sys.argv[1]+'/'; out=sys.argv[2]; now=sys.argv[3:7]; G=12; CW=948; W=2*CW+3*G; B='/home/user/ntraholic-vita-port/port/fonts/PortSans-Bold.ttf'; F=ImageFont.truetype(B,28)
m9=Image.open(T+'mix9.png').convert('RGB'); m10=Image.open(T+'mix10.png').convert('RGB'); cw,ch=m9.width/2,m9.height/3
def cell(m,c,r,x0,y0,x1,y1): k=(cw-8)/960; ox,oy=c*cw+6-(c*3),r*ch+8; return m.crop((round(ox+x0*k),round(oy+y0*k),round(ox+x1*k),round(oy+y1*k)))
stocks=(84,4,956,536); panel=(0,0,960,188); ride=(4,4,952,536)
rows=[(cell(m10,1,1,*stocks),Image.open(T+now[0]).convert('RGB').crop(stocks)),(cell(m9,0,0,*panel),Image.open(T+now[1]).convert('RGB').crop(panel)),(Image.open(T+'tiles_now.png').convert('RGB'),Image.open(T+'tiles_new.png').convert('RGB')),(cell(m9,1,2,*ride),Image.open(T+now[2]).convert('RGB').crop(ride))]
o=Image.new('RGB',(W,2600),(46,43,60)); d=ImageDraw.Draw(o); d.text((G+2,G),'Before',font=F,fill=(201,198,218)); d.text((G*2+CW+2,G),'Now',font=F,fill=(255,232,21)); y=G+42
for a,b in rows:
    h=round(CW*b.height/b.width); o.paste(a.resize((CW,h),Image.LANCZOS),(G,y)); o.paste(b.resize((CW,h),Image.LANCZOS),(G*2+CW,y)); y+=h+G
o=o.crop((0,0,W,y)); o.save(out); print(o.size)
