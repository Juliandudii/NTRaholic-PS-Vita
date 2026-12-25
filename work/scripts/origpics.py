# origpics.py <game data> <out dir> <file:pid:name>...: the game's own pictures as PNGs
import sys,os
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert as c
from PIL import Image
data,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
for a in sys.argv[3:]:
    f,p,n=a.split(':'); W,H,_,px=c.pixels(data,f,int(p)); im=Image.fromarray(px[::-1].astype('uint8')); im.save(f'{out}/{n}.png'); print(n,im.size,im.mode)
