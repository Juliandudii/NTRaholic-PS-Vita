import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import getpic, pictures as pic, numpy as np
from PIL import Image
p=getpic.get('resources.assets',1085); print(p.shape, len(np.unique(p.reshape(-1,4),axis=0)), np.unique(p[:,:,3])[:10])
a=pic.premultiply(p); e=pic.enlarge(a); print(e.shape)
bg=np.array([170,190,180],np.float32)
def on(x): x=x.astype(np.float32); return (x[:,:,:3]+bg*(1-x[:,:,3:4]/255)).clip(0,255).astype(np.uint8)
o=Image.fromarray(on(a)); o4=o.resize((o.width*4,o.height*4),Image.NEAREST).crop((160,0,960,800)); e2=Image.fromarray(on(e)); e4=e2.resize((e2.width*2,e2.height*2),Image.NEAREST).crop((160,0,960,800))
s=Image.new('RGB',(1610,800),(255,0,255)); s.paste(o4,(0,0)); s.paste(e4,(810,0)); s.save('v2/61/fig/orig.png')
