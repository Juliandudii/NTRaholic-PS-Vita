# mont.py <out.png> <columns> <scale> <crop x0,y0,x1,y1 or -> files…
import sys; from PIL import Image
out,col,sc,crop=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; ims=[]
for f in sys.argv[5:]:
    im=Image.open(f).convert('RGB')
    if crop!='-': im=im.crop(tuple(map(int,crop.split(','))))
    ims.append(im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS))
w,h=ims[0].size; rows=(len(ims)+col-1)//col; o=Image.new('RGB',(col*(w+6)+6,rows*(h+6)+6),(40,40,60))
for i,im in enumerate(ims): o.paste(im,(6+i%col*(w+6),6+i//col*(h+6)))
o.save(out); print(o.size)
