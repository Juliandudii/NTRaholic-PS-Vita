import sys
from PIL import Image
out,cols,sc,box=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),tuple(map(int,sys.argv[4].split(',')))
ims=[Image.open(f).convert('RGB').crop(box) for f in sys.argv[5:]]; w,h=int(ims[0].width*sc),int(ims[0].height*sc); rows=(len(ims)+cols-1)//cols
r=Image.new('RGB',(cols*(w+8),rows*(h+8)),(90,90,90))
for i,m in enumerate(ims): r.paste(m.resize((w,h),Image.NEAREST),(i%cols*(w+8)+4,i//cols*(h+8)+4))
r.save(out)
