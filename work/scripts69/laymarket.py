# lays the game's own street (exact cut-out) over the painted quarter. laymarket.py <painted.png> <left> <top> <k> <e|n|r|a|-> <out.png>
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
a=Image.open(sys.argv[1]).convert('RGB'); l,t,k=[float(v) for v in sys.argv[2:5]]; v=sys.argv[5]
if v!='-':
    c=Image.open(f'/tmp/claude-0/s/686048721286/scratchpad/v2/69/cutm/{v}_cut.png'); w,h=a.size
    X,Y=(l+2548),(t+1149); c=c.crop((int(X),int(Y),int(X+w/k),int(Y+h/k))).resize((w,h),Image.BOX if k<1 else Image.NEAREST); a.paste(c.convert('RGB'),(0,0),c.getchannel('A'))
a.save(sys.argv[6]); print(a.size)
