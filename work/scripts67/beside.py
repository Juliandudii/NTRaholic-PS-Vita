"""beside.py <out.png> <name> <x> <y> [zoom]: one of my drawings next to the clothed figure on the balcony, both on the same pixel grid; then both as the console shows them"""
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art')
import outdoors, numpy as np
from sprite import *
D='/tmp/claude-0/s/686048721286/scratchpad/v2/67/ori/'; z=int(sys.argv[5]) if len(sys.argv)>5 else 5
man=Image.open(D+'man_crop.png').crop((0,0,200,230)); c=outdoors.JOBS[sys.argv[2]]().image(); im=Image.new('RGBA',(330,230),(150,152,146,255)); im.alpha_composite(man,(0,0)); im.alpha_composite(c,(int(sys.argv[3]),int(sys.argv[4])))
im.resize((330*z,230*z),Image.NEAREST).convert('RGB').save(sys.argv[1])
