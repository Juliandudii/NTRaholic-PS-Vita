# sheet2.py <out> <columns> <zoom> <x0,y0,x1,y1 or -> <pictures without .png...> (folder of the first argument)
import sys,os
from PIL import Image
o,c,z,b=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; l=sys.argv[5:]; d=os.path.dirname(o)
ims=[Image.open(os.path.join(d,n+'.png')).convert('RGB') for n in l]
if b!='-': ims=[i.crop(tuple(map(int,b.split(',')))) for i in ims]
ims=[i.resize((int(i.width*z),int(i.height*z)),Image.LANCZOS) for i in ims]; w,h=ims[0].size
im=Image.new('RGB',(c*(w+6),((len(l)+c-1)//c)*(h+6)),(90,90,90))
for k,i in enumerate(ims): im.paste(i,(k%c*(w+6),k//c*(h+6)))
im.save(o)
