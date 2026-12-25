# origpic.py <game data> <name> <w> <h> <out>: the game's own picture as PNG
import sys,json,os
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert as c
from PIL import Image
data,name,w,h,out=sys.argv[1:6]
for t in json.load(open('/tmp/claude-0/s/686048721286/scratchpad/textures.json')):
    if t['name']==name and t['w']==int(w) and t['h']==int(h):
        W,H,_,px=c.pixels(data,t['file'],t['pid']); print(t['file'],t['pid'],W,H,px.shape,px.dtype); Image.fromarray(px[::-1].astype('uint8')).save(out); break
