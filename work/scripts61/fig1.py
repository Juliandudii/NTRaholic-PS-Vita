import sys; sys.path[:0]=['/tmp/claude-0/s/686048721286/scratchpad/scripts','/home/user/ntraholic-vita-port/converter','/tmp/claude-0/s/686048721286/scratchpad/scripts61']
import getpic, pictures as pic, numpy as np, trace1, time
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/'
p=getpic.get('resources.assets',1085); a=pic.premultiply(p); h,w=a.shape[:2]
bg=np.array([170,190,180],np.float32)
def on(x): x=x.astype(np.float32); return (x[:,:,:3]+bg*(1-x[:,:,3:4]/255)).clip(0,255).astype(np.uint8)
t=time.time(); r2=trace1.redraw(a,w*4,h*4,order=2); r3=trace1.redraw(a,w*4,h*4,order=3); print(time.time()-t)
e=pic.enlarge(pic.enlarge(a)); s=Image.new('RGB',(2410,800),(255,0,255))
for i,x in enumerate((e,r2,r3)): s.paste(Image.fromarray(on(x)).crop((160,0,960,800)),(i*805,0))
s.save(S+'v2/61/fig/tr1.png')
