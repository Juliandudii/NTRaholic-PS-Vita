"""scenes.py <out.png>: the props put together as the pages show them, two screen pixels per pixel"""
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art')
from PIL import Image
import props as p, goods as g
def drawn(n): return p.JOBS[n]().drawn(1.0) if n in p.JOBS else g.JOBS[n]().drawn(1.0)
def put(o, n, x, y): q=drawn(n); o.paste(q,(x,y),q)
room=drawn('corner'); a=room.copy(); 
for n,x,y in (('machine',60,8),('pile0',60,8),('glass',60,8)): put(a,n,x,y)
put(a,'crank2',60+94-84+54-28,8+192+(54+84)//2-36-38)
b=room.copy(); put(b,'player',60,60); put(b,'disc',60+144+74-70-90,60+32+(74+70)//2-26-45); put(b,'label1',60+144+74-70-32,60+32+(74+70)//2-26-16); put(b,'arm2',60+144+166-30-150,60+32+(166+30)//2-26-30)
c=room.copy(); put(c,'pig0',140,120); put(c,'cabinet',300,40)
o=Image.new('RGB',(452*2+10,610),(30,28,44)); o.paste(a,(0,0)); o.paste(b,(462,0)); o.paste(c,(0,310)); 
d=Image.new('RGBA',(304,84),(0,0,0,0)); 
sky=Image.new('RGB',(304,200),(124,162,226)); 
def tint(n,c):
    q=drawn(n); r=Image.new('RGBA',q.size,c+(255,)); r.putalpha(q.getchannel('A')); return r
for n,c,y in (('town0',(104,114,194),70),('town1',(74,89,128),116)): t=tint(n,c); sky.paste(t,(0,y),t)
o.paste(sky,(480,330)); o.resize((o.width*2,o.height*2),0).save(sys.argv[1])
