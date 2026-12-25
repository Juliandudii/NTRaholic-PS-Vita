"""catpose.py <out.png> <zoom> <x> <x0,y0,x1,y1> part@dx,dy ...: the cat's parts in one pixel system (AT of each sheet on one point of the rail: x along it in stage pixels, in its middle), on the bare balcony"""
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); import cat; from PIL import Image
out,z,X=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); box=[int(v) for v in sys.argv[4].split(',')]; im=Image.open('/tmp/claude-0/s/686048721286/scratchpad/v2/67/stage/balcony.png').convert('RGBA')
Y=148.25+.5*X-6+5.75*0; O=(X+11.5,148.25+.5*X-5.75)      # the middle of the rail's top beside the point X of its front edge
for a in sys.argv[5:]:
    n,_,r=a.partition('@'); dx,dy=[float(v) for v in r.split(',')] if r else (0,0); s=cat.JOBS[n](); p=s.at; im.alpha_composite(s.image(),(round(O[0]-p[0]+dx),round(O[1]-p[1]+dy)))
im=im.crop(box); im.resize((im.width*z,im.height*z),Image.NEAREST).convert('RGB').save(out)
