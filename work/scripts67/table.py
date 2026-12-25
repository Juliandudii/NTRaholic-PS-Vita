import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import tabletop as T; from PIL import Image
Z=2; out=sys.argv[1]
def put(o,s,x,y): im=s.image(); o.paste(im,(round(x),round(y)),im)
m=T.music().image().convert('RGBA'); put(m,T.player(),T.MX,T.MY); put(m,T.disc(),T.MX+58,T.MY+33); put(m,T.label(0),T.MX+116,T.MY+62); put(m,T.arm(2),T.MX+130,T.MY+74)
b=T.bank().image().convert('RGBA')
def pin(o,s,x,y): put(o,s,x-s.at[0],y-s.at[1])
pin(b,T.pig_shade(),T.BX,T.BY); pin(b,T.coins(2),T.BX-104,T.BY-34); pin(b,T.pig(0),T.BX,T.BY); pin(b,T.coins(1),T.BX+92,T.BY+34)
c=T.bank().image().convert('RGBA'); pin(c,T.pig_shade(),T.BX,T.BY); pin(c,T.pig(1),T.BX,T.BY); pin(c,T.coins(0),T.BX+92,T.BY+34)
o=Image.new('RGBA',(872*1,360*2+10),(46,43,60,255)); o.paste(b.resize((872,352),0),(0,0)); o.paste(c.resize((872,352),0),(0,362)); o.convert('RGB').save(out); print(o.size)
