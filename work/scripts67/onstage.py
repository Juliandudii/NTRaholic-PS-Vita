"""onstage.py <out.png> <zoom> <x0,y0,x1,y1> name@X,Y:px,py ...: sheets of outdoors.py on the bare balcony, their point px,py at the stage's X,Y (pixels of the drawings)"""
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import importlib; from PIL import Image
out,z=sys.argv[1],float(sys.argv[2]); box=[int(v) for v in sys.argv[3].split(',')]; im=Image.open('/tmp/claude-0/s/686048721286/scratchpad/v2/67/stage/balcony.png').convert('RGBA'); mod=[importlib.import_module(m) for m in ('outdoors',)]
for a in sys.argv[4:]:
    n,r=a.split('@'); q,p=r.split(':'); X,Y=[float(v) for v in q.split(',')]; px,py=[float(v) for v in p.split(',')]
    s=[m for m in mod if n in m.JOBS][0].JOBS[n]().image(); im.alpha_composite(s,(max(0,round(X-px)),max(0,round(Y-py))),(max(0,-round(X-px)),max(0,-round(Y-py))))
im=im.crop(box); im.resize((round(im.width*z),round(im.height*z)),Image.NEAREST).convert('RGB').save(out)
