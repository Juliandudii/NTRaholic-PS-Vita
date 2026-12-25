"""garden.py <out.png> <zoom> <x0,y0,x1,y1> name@X ...: sheets with a point of their own (.at) on the front edge of the rail at stage pixel X, on the bare balcony"""
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); import outdoors; from PIL import Image
out,z=sys.argv[1],int(sys.argv[2]); box=[int(v) for v in sys.argv[3].split(',')]; im=Image.open('/tmp/claude-0/s/686048721286/scratchpad/v2/67/stage/balcony.png').convert('RGBA')
for a in sys.argv[4:]:
    n,_,r=a.partition('@'); r=[float(v) for v in r.split(',')]; X=r[0]; Y=148.25+.5*X; dx,dy=(r[1:3] if len(r)>2 else (0,0)); X+=dx; Y+=dy
    if n.startswith(('cat','find')): X+=11.5; Y-=5.75
    s=outdoors.JOBS[n](); im.alpha_composite(s.image(),(max(0,round(X-s.at[0])),max(0,round(Y-s.at[1]))),(max(0,-round(X-s.at[0])),max(0,-round(Y-s.at[1]))))
im=im.crop(box); im.resize((im.width*z,im.height*z),Image.NEAREST).convert('RGB').save(out)
