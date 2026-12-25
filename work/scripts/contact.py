# contact.py <out> <cell w> <cell h> <columns> <files...>: pictures side by side on a checkered blue ground with their names
import sys; from PIL import Image,ImageDraw
out,w,h,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); fs=sys.argv[5:]; r=(len(fs)+c-1)//c; o=Image.new('RGB',(c*(w+8),r*(h+22)),(40,60,90)); d=ImageDraw.Draw(o)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGBA'); k=min(w/im.width,h/im.height,3); im=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS); x=i%c*(w+8)+4; y=i//c*(h+22)+16; o.paste(im,(x,y),im); d.text((x,y-14),'%s %dx%d'%(f.split('/')[-1][:-4],*Image.open(f).size),fill=(255,255,160))
o.save(out)
