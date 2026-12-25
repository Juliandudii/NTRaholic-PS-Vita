"""contact sheet of the game's own (harmless) balcony and home furniture at twice their size, on grey"""
import sys; from PIL import Image
D='/tmp/claude-0/s/686048721286/scratchpad/v2/67/ori/'; out=sys.argv[1]; z=float(sys.argv[2]); names=sys.argv[3:]
W=1880; x=y=10; row=0; im=Image.new('RGB',(W,3000),(150,152,146))
for n in names:
    p=Image.open(D+n+'.png').convert('RGBA'); b=p.getbbox(); p=p.crop(b); p=p.resize((int(p.width*z),int(p.height*z)),Image.NEAREST); print(n,p.width/z,p.height/z)
    if x+p.width>W: x=10; y+=row+10; row=0
    im.paste(p,(x,y),p); x+=p.width+14; row=max(row,p.height)
im.crop((0,0,W,min(3000,y+row+10))).save(out)
