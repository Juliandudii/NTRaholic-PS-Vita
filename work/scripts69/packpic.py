# packpic.py <file name> <pid> <out.png> : the largest stored size of one picture of textures.pack (NTXP v2), as numbers and as a picture
import struct,sys,zlib,numpy as np
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import lz4.block
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad'
f=open(S+'/vnew/textures.pack','rb'); head=f.read(16); print(head[:4],struct.unpack('<3I',head[4:]))
n=struct.unpack('<3I',head[4:])[1]; tab=f.read(48*n); want=(int(sys.argv[2]),zlib.crc32(sys.argv[1].encode())); best=None
for i in range(n):
    pid,file,w,h,x,y,cw,ch,vw,vh,fmt,filt,wrap,z,cs,size,off=struct.unpack('<qI8H4BIIQ',tab[i*48:i*48+48])
    if (pid,file)==want: print(i,w,h,'at',x,y,'of',cw,ch,'shows',vw,vh,'fmt',fmt,'z',z,cs,size); best=best if best and best[0]>=vw*vh else (vw*vh,vw,vh,fmt,cs,size,off)
_,w,h,fmt,cs,size,off=best; f.seek(off); d=f.read(cs); d=lz4.block.decompress(d,uncompressed_size=size) if cs!=size else d; d=np.frombuffer(d,np.uint8); print(len(d))
if fmt==5: pal=d[:1024].reshape(256,4); px=pal[d[1024:].reshape(h,-1)[:, :w]]
elif fmt==6: pal=d[:64].reshape(16,4); q=d[64:].reshape(h,-1); px=pal[np.stack([q&15,q>>4],2).reshape(h,-1)[:, :w]]
else: px=d.reshape(h,w,4)
Image.fromarray(px[::-1]).save(sys.argv[3])
