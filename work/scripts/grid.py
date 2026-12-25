"""grid.py <picture> <out> <cam x> <cam y> <size>: draws the game's coordinates over a picture of a scene"""
import sys
from PIL import Image, ImageDraw
im=Image.open(sys.argv[1]).convert('RGB'); k=1920//im.width if im.width<1920 else 1; im=im.resize((im.width*2,im.height*2),Image.LANCZOS) if im.width<1500 else im
cx,cy,s=map(float,sys.argv[3:6]); W,H=im.size; top=round(2*W/960); u=(W*540/960/2)/s; d=ImageDraw.Draw(im)
X=lambda x:W/2+(x-cx)*u; Y=lambda y:top+W*540/960/2-(y-cy)*u
import math
for i in range(math.floor(cx-s*2),math.ceil(cx+s*2)+1):
    x=X(i); d.line([(x,0),(x,H)],fill=(255,0,0) if i%5==0 else (255,120,120),width=1); d.text((x+2,2),str(i),fill=(255,255,0)); d.text((x+2,H-14),str(i),fill=(255,255,0))
for i in range(math.floor(cy-s),math.ceil(cy+s)+1):
    y=Y(i); d.line([(0,y),(W,y)],fill=(0,0,255) if i%5==0 else (120,120,255),width=1); d.text((2,y+1),str(i),fill=(0,255,255)); d.text((W-22,y+1),str(i),fill=(0,255,255))
im.save(sys.argv[2])
