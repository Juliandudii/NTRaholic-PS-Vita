# getpic.py <file> <pid> <out.png> [x y w h]: one original picture (rows from the top)
import sys,os; sys.path.insert(0,'/home/user/ntraholic-vita-port/converter'); import convert as C, numpy as np
from PIL import Image
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
def get(name,pid):
    a=C.Asset(os.path.join(G,name)); w,h,fmt,filt,wrap,inline,off,size,src=C.texture_info(a.read(pid))
    if src:
        with open(os.path.join(G,os.path.basename(src)),'rb') as f: f.seek(off); raw=f.read(size)
    else: raw=inline
    return C.decode(raw,fmt,w,h)[::-1]
if __name__=='__main__':
    p=get(sys.argv[1],int(sys.argv[2])); im=Image.fromarray(p.copy(),'RGBA'); print(im.size)
    if len(sys.argv)>4: x,y,w,h=map(int,sys.argv[4:8]); im=im.crop((x,y,x+w,y+h))
    bg=Image.new('RGBA',im.size,(110,130,120,255)); bg.alpha_composite(im); bg.convert('RGB').save(sys.argv[3])
