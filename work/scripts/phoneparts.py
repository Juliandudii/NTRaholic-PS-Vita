import sys
from PIL import Image
d='v2/ph/o'
def L(n): return Image.open(f'{d}/{n}.png').convert('RGBA')
o=Image.new('RGBA',(1900,1330),(90,90,100,255))
# phone frame without the middle of its wallpaper
p=L('phone_bg'); q=p.copy(); 
from PIL import ImageDraw
dr=ImageDraw.Draw(q); dr.rectangle((22,30,228,372),fill=(40,40,40,255)); q=q.resize((750,1224),0); o.alpha_composite(q.crop((0,0,750,1224)),(0,0))
o.alpha_composite(L('small_phone').resize((414,549),0),(770,0))
x=1200; y=0
for n,k in (('time_bg',2),('days_bg',2),('pointer',2)):
    i=L(n); i=i.resize((i.width*k,i.height*k),0); o.alpha_composite(i,(x,y)); y+=i.height+8
y=560; x=770
for n,k in (('coin_bg',2),('stamina',2),('stamina2',1)):
    i=L(n); i=i.resize((i.width*k,i.height*k),0); o.alpha_composite(i,(x,y) if n!='coin_bg' else (x,y)); y+=i.height+8
i=L('coin').resize((192,204),0); o.alpha_composite(i,(1500,560))
i=L('excl').resize((68,264),0); o.alpha_composite(i,(1720,560))
o.alpha_composite(L('question').crop((0,0,200,128)).resize((600,384),0),(770,880)); o.alpha_composite(L('answer').crop((0,0,160,87)).resize((480,261),0),(1390,880))
o.convert('RGB').save('v2/ph/parts.png'); print(o.size)
