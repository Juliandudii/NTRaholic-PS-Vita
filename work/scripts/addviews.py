import sys, struct, zlib, os
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert as c, pictures as pic
data,pack=sys.argv[1:3]; new=c.views(data); b=open(pack,'rb').read(); _,ver,n,start=struct.unpack_from('<4sIII',b,0); rows=[]
crc=zlib.crc32(b'walker'); keep=[]
for i in range(n):
    pid,file,w,h,x,y,cw,ch,vw,vh,kind,sm,wr,only,packed,size,at=struct.unpack_from('<qIHHHHHHHHBBBBIIQ',b,16+48*i)
    if file!=crc: rows.append((file,pid,only,w,h,x,y,cw,ch,vw,vh,kind,sm,wr,packed,size,at-start))
end=max(r[-1]+r[-3] for r in rows); body=[b[start:start+end]]; at=end
for name,pid,w,h,x,y,cw,ch,vw,vh,kind,sm,wr,sz,z in new: rows.append((crc,pid,0,w,h,x,y,cw,ch,vw,vh,kind,sm,wr,len(z),sz,at)); body.append(z); at+=len(z); print(pid,(w,h),(vw,vh),kind,len(z))
rows.sort(); pic.write_pack(pack+'.new',rows,body); os.replace(pack+'.new',pack); print(len(rows),'pictures',os.path.getsize(pack))
