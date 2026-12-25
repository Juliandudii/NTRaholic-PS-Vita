import sys; from PIL import Image, ImageDraw, ImageFont
T=sys.argv[1]; out=sys.argv[2]; W=1920; G=10; B='/home/user/ntraholic-vita-port/port/fonts/PortSans-Bold.ttf'
F=ImageFont.truetype(B,26); f=ImageFont.truetype(B,20); names=['weather','tasks','trophies','gear','bank','arcade','capsule','lucky','music']; title=dict(weather='Weather',tasks='Tasks',trophies='Trophies',gear='Gear',bank='Bank',arcade='Arcade',capsule='Capsules',lucky='Lucky',music='Music')
old=Image.open(T+'/m_c0.png').convert('RGB'); cw,ch=old.width/3,old.height/3
def before(n): i=names.index(n); x,y=(i%3)*cw,(i//3)*ch; k=cw/961; x0=(28 if n in ('arcade','capsule') else 60)*k; return old.crop((round(x+x0),round(y+6*k),round(x+955*k),round(y+540*k)))
def now(n): a=Image.open(f'{T}/n0_{n}.png').convert('RGB'); x0={'arcade':26,'capsule':34,'lucky':72,'music':70}.get(n,82); return a.crop((x0,4,958,540))
def row(ims,y,cap):
    h=(W-G*(len(ims)+1))/sum(i.width/i.height for i in ims); x=G
    for n,i in zip(cap,ims): i=i.resize((round(i.width/i.height*h),round(h)),Image.LANCZOS); o.paste(i,(round(x),y)); x+=i.width+G
    return y+round(h)
o=Image.new('RGB',(W,2000),(46,43,60)); d=ImageDraw.Draw(o); y=G; d.text((G+2,y),'Before',font=F,fill=(201,198,218)); y+=38; y=row([before(n) for n in names],y,names); y+=16; d.text((G+2,y),'Now',font=F,fill=(255,232,21)); y+=38
for r in (['weather','tasks','trophies'],['gear','bank','lucky'],['capsule','arcade','music']): y=row([now(n) for n in r],y,r)+G
o=o.crop((0,0,W,y)); o.save(out); print(o.size)
