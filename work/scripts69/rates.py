# how finely the game's own flat and balcony pictures are stored: pixels of the largest stored size per pixel of the original
import struct,sys,collections
f=open('/tmp/claude-0/s/686048721286/scratchpad/vnew/textures.pack','rb'); h=struct.unpack('<4I',f.read(16)); n=h[2]; c=collections.Counter(); big=[]
for i in range(n):
    pid,file,w,hh,x,y,cw,ch,vw,vh,fmt,filt,wrap,z,cs,sz,off=struct.unpack('<qI8H4BIIQ',f.read(48))
    if (z&15)==0 and cw*ch>200*200: c[round(vw/max(1,cw)*20)/20]+=1
print(sorted(c.items()))
