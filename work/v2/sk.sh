#!/bin/bash
# draws the skin pictures and puts the wanted ones into one sheet: sk.sh <zoom> names...
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; k=$1; shift; rm -f v2/sk/jobs.txt; python3 -I /home/user/ntraholic-vita-port/port/art/skin.py v2/sk && node /home/user/ntraholic-vita-port/port/art/render.js v2/sk /home/user/ntraholic-vita-port/port/fonts && $S/venv/bin/python -I - $k "$@" <<'P'
import sys
from PIL import Image
k=float(sys.argv[1]); ims=[Image.open(f'v2/sk/{n}.png').convert('RGBA') for n in sys.argv[2:]]; ims=[i.resize((int(i.width*k),int(i.height*k)),1) for i in ims]
x=y=h=0; pos=[]; W=1880
for i in ims:
    if x+i.width+12>W: x=0; y+=h+12; h=0
    pos.append((x+6,y+6)); x+=i.width+12; h=max(h,i.height)
o=Image.new('RGBA',(W,y+h+12),(96,100,112,255))
for i,p in zip(ims,pos): o.alpha_composite(i,p)
o.convert('RGB').save('v2/sk/_b.png'); print(o.size)
P
