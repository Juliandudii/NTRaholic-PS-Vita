import sys, numpy as np
sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import goods
from PIL import Image
W=Image.new('RGB',(1100,420),(90,96,120)); x=10
for n,k in (('fx_petal0',16),('fx_petal1',16),('gear_trail',8),('gear_trail_b',4)):
    if n not in goods.JOBS: print('no',n); continue
    a=Image.fromarray(np.asarray(goods.JOBS[n]().px)).convert('RGBA'); a=a.resize((a.width*k//1,a.height*k//1),Image.NEAREST); W.paste(a,(x,10),a); g=__import__('PIL.ImageDraw',fromlist=['x']).Draw(W); g.rectangle((x-1,9,x+a.width,10+a.height),outline=(255,255,255)); x+=a.width+12
W.save('/tmp/claude-0/s/686048721286/scratchpad/v2/70/look1.png')
