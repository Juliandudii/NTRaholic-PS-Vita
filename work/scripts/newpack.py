# newpack.py <game data> <old textures.pack> <out folder>: writes textures.pack in the new order and objects.pack, without converting pictures again
import sys, struct, os, time
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert as c, pictures as pic
if __name__=='__main__':
    data,pack,out=sys.argv[1:4]; d=open(pack,'rb').read(); _,ver,n,start=struct.unpack_from('<4sIII',d,0); rows=[]; z=[]
    for i in range(n):
        pid,file,w,h,x,y,cw,ch,vw,vh,kind,sm,wr,only,packed,size,at=struct.unpack_from('<qIHHHHHHHHBBBBIIQ',d,16+48*i); rows.append([file,pid,only,w,h,x,y,cw,ch,vw,vh,kind,sm,wr,packed,size,0]); z.append(d[at:at+packed]); import lz4.block; rows[-1][2]=only&15|int(pic.solid(kind,lz4.block.decompress(z[-1],uncompressed_size=size)))<<7
    rank=c.importance(); order=sorted(range(n),key=lambda i:(rank(rows[i]),i)); at=0
    for i in order: rows[i][16]=at; at+=rows[i][14]
    pic.write_pack(out+'/textures.pack.new',rows,[z[i] for i in order]); os.replace(out+'/textures.pack.new',out+'/textures.pack'); t=time.time(); c.objects(data,out,4); c.write_list(out); print('%.0f s'%(time.time()-t)); print(open(out+'/files.txt').read())
