"""closeup.py <out.png>: watering, finds, young plants, at the size of the pixels x4"""
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); import outdoors; from PIL import Image
st=Image.open('/tmp/claude-0/s/686048721286/scratchpad/v2/67/stage/balcony.png').convert('RGBA')
def put(im,n,X,dx=0,dy=0):
    s=outdoors.JOBS[n](); x,y=X+dx,148.25+.5*X+dy
    if n.startswith(('cat','find')): x+=11.5; y-=5.75
    im.alpha_composite(s.image(),(max(0,round(x-s.at[0])),max(0,round(y-s.at[1]))),(max(0,-round(x-s.at[0])),max(0,-round(y-s.at[1])))); return s
a=st.copy(); put(a,'box',228); put(a,'sprout',228); put(a,'box',604); put(a,'berry2',604); put(a,'find_coins',745); put(a,'cat_shade',800); put(a,'cat_tail3',800); put(a,'cat_paw2',800); put(a,'cat_upr',800)
s=outdoors.JOBS['can2'](); im=s.image(); soil=(228+52-16,148.25+.5*(228+52)+8+4); sp=s.spout; px,py=soil[0]+14,soil[1]-52; a.alpha_composite(im,(round(px-sp[0]-s.at[0]),round(py-sp[1]-s.at[1]))); print('spout',sp,'size',im.size,'at',s.at)
b=st.copy(); put(b,'box',92); put(b,'chili2',92); put(b,'box',228); put(b,'tomato1',228); put(b,'weed',228); put(b,'box',604); put(b,'radish2',604); put(b,'find_ball',745); put(b,'cat_shade',800); put(b,'cat_tail0',800); put(b,'cat_paw1',800); put(b,'cat_lookl',800)
z=3; parts=[a.crop((180,170,400,400)),a.crop((560,380,880,620)),b.crop((50,130,370,370)),b.crop((560,380,880,620))]; W=max(p.width for p in parts)*2*z+10; o=Image.new('RGB',(W,parts[0].height*z+parts[2].height*z+10))
o.paste(parts[0].resize((parts[0].width*z,parts[0].height*z),0).convert('RGB'),(0,0)); o.paste(parts[1].resize((parts[1].width*z,parts[1].height*z),0).convert('RGB'),(parts[0].width*z+10,0)); o.paste(parts[2].resize((parts[2].width*z,parts[2].height*z),0).convert('RGB'),(0,parts[1].height*z-20)); o.paste(parts[3].resize((parts[3].width*z,parts[3].height*z),0).convert('RGB'),(parts[2].width*z+10,parts[1].height*z+0)); o.save(sys.argv[1]); print(o.size)
