import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import games as G; from PIL import Image
o=Image.new('RGBA',(1110,1000),(70,72,100,255))
def put(n,x,y):
    d=G.JOBS[n]().drawn(1); im=Image.fromarray(d) if not isinstance(d,Image.Image) else d; o.paste(im,(x,y),im)
put('ar_meadow',5,5); put('ar_tray',555,5)
for i in range(4): put(f'ar_box{i}',5+(i%2)*220,480+(i//2)*40)
put('ar_street',5,570); put('ar_moon',460,480); put('ar_cloud',560,480); put('ar_trolley',700,480); put('ar_beam',770,480); put('ar_beam',806,480)
for k in range(4): put(f'ar_fox{k}',40+k*60,60); put(f'ar_fox{k}x',40+k*60,120)
put('ar_berry',300,66); put('ar_star',350,66)
for i in range(3): put('ar_coin',612+i*110,23)
o=o.crop((0,0,1110,640)).convert('RGB'); o=o.resize((o.width*3//2,o.height*3//2),0); o.save(sys.argv[1]); print(o.size)
