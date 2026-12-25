import sys; sys.path[:0]=['/tmp/claude-0/s/686048721286/scratchpad/scripts','/home/user/ntraholic-vita-port/converter','/tmp/claude-0/s/686048721286/scratchpad/scripts61']
import getpic, pictures as pic, numpy as np, trace2 as T, time
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/'
p=getpic.get('resources.assets',1085)[0:250,40:240]; a=pic.premultiply(p); h,w=a.shape[:2]
bg=np.array([170,190,180],np.float32)
def on(x): x=x.astype(np.float32); return (x[:,:,:3]+bg*(1-x[:,:,3:4]/255)).clip(0,255).astype(np.uint8)
r=[T.redraw(a,w*6,h*6,**k) for k in (dict(rounds=160,hold=.004,limit=.45),dict(rounds=300,hold=.004,limit=.7),dict(rounds=300,hold=.0005,limit=1.))]
s=Image.new('RGB',(1810,900),(255,0,255))
for i,x in enumerate(r): s.paste(Image.fromarray(on(x)).crop((450,450,1050,1350)),(i*605,0))
s.save(S+'v2/61/fig/tr3.png')
