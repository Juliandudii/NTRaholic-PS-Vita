import sys
from PIL import Image
out=sys.argv[1]; cols=int(sys.argv[2]); f=sys.argv[3:]
ims=[Image.open(x).convert('RGB') for x in f]; w,h=960,544; r=(len(ims)+cols-1)//cols
o=Image.new('RGB',(cols*(w+8)-8,r*(h+8)-8),(255,0,255))
for i,m in enumerate(ims): o.paste(m,(i%cols*(w+8),i//cols*(h+8)))
o.save(out)
