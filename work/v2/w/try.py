import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import numpy as np, walker
from PIL import Image
O=sys.argv[1]; L=lambda n: np.asarray(Image.open(O+'/'+n).convert('RGBA'))
f=walker.front(L('front_src.png'),412); t=walker.turned(L('robe_8246.png'),L('back.png')); Image.fromarray(f).save(O+'/front.png'); Image.fromarray(t).save(O+'/turned.png')
sh=Image.new('RGB',(760,560),(196,180,140)); x=6
for i in (Image.open(O+'/robe_8246.png'),Image.fromarray(t),Image.fromarray(f)): sh.paste(i,(x,6),i); x+=i.width+14
sh.crop((0,0,x,560)).resize((x*2,1120),0).save(O+'/cmp.png')
