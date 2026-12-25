"""tryredraw.py <in.png> <x0,y0,x1,y1> <out.png> <scale>: a sprite as the converter stores it for this size"""
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import numpy as np, redraw
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA').crop(tuple(int(v) for v in sys.argv[2].split(','))); print(im.size, [n for n in dir(redraw) if not n.startswith('_')])
