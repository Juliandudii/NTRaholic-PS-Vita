"""sheet.py <out.png> <columns> <cell w> <cell h> <zoom> <bg hex> names... : pictures of tailor/port.pack with their names"""
import sys,struct,zlib; import numpy as np, lz4.block; from PIL import Image, ImageDraw, ImageFont
D=open('/home/user/ntraholic-vita-port/port/tailor/port.pack','rb').read(); n=struct.unpack_from('<4sIII',D,0)[2]; T={}
for i in range(n):
    pid,file,w,h,x,y,cw,ch,vw,vh,kind,smooth,wrap,only,packed,size,at=struct.unpack_from('<qIHHHHHHHHBBBBIIQ',D,16+48*i)
    if file==zlib.crc32(b'port'): T.setdefault(pid,(w,h,kind,packed,size,at))
def pic(name):
    w,h,kind,packed,size,at=T[zlib.crc32(name.encode())]; raw=lz4.block.decompress(D[at:at+packed],uncompressed_size=size)
    if size==w*h*4: a=np.frombuffer(raw,np.uint8).reshape(h,w,4)
    elif size==w*h: a=np.dstack([np.full((h,w,3),255,np.uint8),np.frombuffer(raw,np.uint8).reshape(h,w)])
    else: pal=np.frombuffer(raw[:1024],np.uint8).reshape(256,4); a=pal[np.frombuffer(raw[1024:],np.uint8).reshape(h,w)]
    a=a[::-1].astype(np.float32); al=a[...,3:]; c=np.where(al>0,a[...,:3]*255/np.maximum(al,1),0) if size!=w*h else a[...,:3]; return Image.fromarray(np.dstack([c.clip(0,255),al]).astype(np.uint8))
if __name__=='__main__':
    out,cols,cw,ch,z,bg=sys.argv[1],*map(int,sys.argv[2:5]),float(sys.argv[5]),sys.argv[6]; names=sys.argv[7:]; bgc=tuple(int(bg[i:i+2],16) for i in (0,2,4)); rows=-(-len(names)//cols); o=Image.new('RGB',(cols*cw,rows*ch),bgc); d=ImageDraw.Draw(o); F=ImageFont.truetype('/home/user/ntraholic-vita-port/port/fonts/PortSans-Regular.ttf',11)
    for i,nm in enumerate(names):
        x,y=i%cols*cw,i//cols*ch; p=pic(nm) if zlib.crc32(nm.encode()) in T else None
        if p: p=p.resize((round(p.width*z),round(p.height*z)),Image.NEAREST); o.paste(p,(x+(cw-p.width)//2,y+(ch-14-p.height)//2),p)
        d.text((x+3,y+ch-13),nm+('' if p else ' ??'),font=F,fill=(255,255,255) if sum(bgc)<380 else (40,40,40))
    o.save(out); print(o.size)
