# two.py <out> <columns> <pictures...>: several pictures of the screen side by side at full size
import sys
from PIL import Image
o,c=sys.argv[1],int(sys.argv[2]); im=[Image.open(p).convert('RGB') for p in sys.argv[3:]]; w,h=im[0].size; W=Image.new('RGB',(w*c,h*((len(im)+c-1)//c)))
for i,p in enumerate(im): W.paste(p,(i%c*w,i//c*h))
W.save(o)
