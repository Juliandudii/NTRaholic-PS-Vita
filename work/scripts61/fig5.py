import sys; sys.path[:0]=['/tmp/claude-0/s/686048721286/scratchpad/scripts','/home/user/ntraholic-vita-port/converter']
import getpic, pictures as pic, numpy as np, redraw as R, time
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/'
bg=np.array([170,190,180],np.float32)
def on(x): x=x.astype(np.float32); return (x[:,:,:3]+bg*(1-x[:,:,3:4]/255)).clip(0,255).astype(np.uint8)
a=pic.premultiply(getpic.get('resources.assets',1085)); h,w=a.shape[:2]; o=R.Outlines(a); x=o.draw(w*8,h*8); box=(70,330,170,430)
s=Image.new('RGB',(1610,800),(255,0,255)); s.paste(Image.fromarray(on(a)).crop(box).resize((800,800),0),(0,0)); s.paste(Image.fromarray(on(x)).crop(tuple(8*v for v in box)),(805,0)); s.save(S+'v2/61/fig/r5.png')
