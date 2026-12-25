# cut.py <out.gif> <out.png> name:x0,y0,x1,y1:first:last:still:caption ...
import sys, os, subprocess, tempfile, glob
from PIL import Image, ImageDraw, ImageFont
F='/tmp/claude-0/s/686048721286/scratchpad/v2/65/film/f/'; FONT='/home/user/ntraholic-vita-port/port/fonts/PortUI-Bold.ttf'
W,H,C=640,360,46; bg=(27,10,24)
def frame(p,box,cap,scale=1):
    w,h,c=W*scale,H*scale,C*scale; im=Image.new('RGB',(w,h+c),bg); s=Image.open(p).convert('RGB').crop(box); k=min(w/s.width,h/s.height); s=s.resize((round(s.width*k),round(s.height*k)),Image.LANCZOS); im.paste(s,((w-s.width)//2,(h-s.height)//2))
    d=ImageDraw.Draw(im); f=ImageFont.truetype(FONT,20*scale); d.text((w/2,h+c/2),cap,font=f,fill=(255,239,247),anchor='mm'); return im
out,png=sys.argv[1:3]; d=tempfile.mkdtemp(dir='/tmp/claude-0/s/686048721286/scratchpad/v2/65/film'); n=0; stills=[]
for a in sys.argv[3:]:
    name,box,first,last,still,cap=a.split(':',5); box=tuple(map(int,box.split(','))); ps=sorted(glob.glob(F+name+'_*.png')); last=min(int(last),len(ps)-1)
    for i in range(int(first),last+1): frame(ps[i],box,cap).save('%s/%05d.png'%(d,n)); n+=1
    stills.append(frame(ps[int(still)],box,cap,2))
subprocess.run(['ffmpeg','-v','error','-y','-framerate','20','-i',d+'/%05d.png','-filter_complex','split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle','-loop','0',out],check=True)
w,h=stills[0].size; m=Image.new('RGB',(w*2+24,h*((len(stills)+1)//2)+12*((len(stills)+1)//2-1)),bg)
for i,s in enumerate(stills): m.paste(s,((i%2)*(w+24),(i//2)*(h+12)))
m.resize((m.width*2//3,m.height*2//3),Image.LANCZOS).save(png); print(n,'pictures',os.path.getsize(out)//1024,'KB',m.size)
