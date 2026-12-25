import sys
from PIL import Image
d,out,k,cols,*n=sys.argv[1:]; k=int(k); cols=int(cols)
ims=[Image.open(f'{d}/{x}.png').convert('RGBA') for x in n]; ims=[i.resize((i.width*k,i.height*k),0) for i in ims]
w=max(i.width for i in ims)+12; h=max(i.height for i in ims)+12; r=(len(ims)+cols-1)//cols
o=Image.new('RGBA',(w*cols,h*r),(70,70,80,255))
for j,i in enumerate(ims): o.alpha_composite(i,(j%cols*w+6,j//cols*h+6))
o.convert('RGB').save(out); print(o.size)
