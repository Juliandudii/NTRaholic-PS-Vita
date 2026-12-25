# grid.py <out.png> <columns> <share of the size> <pictures...>
import sys
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
o,c,k=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); ims=[Image.open(p).convert('RGB') for p in sys.argv[4:]]; w,h=[int(v*k) for v in ims[0].size]; r=(len(ims)+c-1)//c; out=Image.new('RGB',(w*c+4*(c-1),h*r+4*(r-1)),(255,0,255))
for i,m in enumerate(ims): out.paste(m.resize((w,h),Image.LANCZOS),((i%c)*(w+4),(i//c)*(h+4)))
out.save(o); print(out.size)
