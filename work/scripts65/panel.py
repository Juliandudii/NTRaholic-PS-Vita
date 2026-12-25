# panel.py <out.png> <columns> file[:x0,y0,x1,y1] …  every picture in a 960x544 field, cut ones in the middle of it
import sys; from PIL import Image
out,col=sys.argv[1],int(sys.argv[2]); v=sys.argv[3:]; rows=(len(v)+col-1)//col; g=8; o=Image.new('RGB',(col*(960+g)+g,rows*(544+g)+g),(27,10,24))
for i,a in enumerate(v):
    f,_,c=a.partition(':'); im=Image.open(f).convert('RGB')
    if c: im=im.crop(tuple(map(int,c.split(','))))
    x=g+i%col*(960+g); y=g+i//col*(544+g); o.paste((27,10,24),(x,y,x+960,y+544)); o.paste(im,(x+(960-im.width)//2,y+(544-im.height)//2))
o.save(out); print(o.size)
