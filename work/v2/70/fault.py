import os,struct,shutil,lz4.block,numpy as np
S='/tmp/claude-0/s/686048721286/scratchpad'; D=S+'/v2/70/fault'
for n in ('objects.pack','files.txt'):
    if not os.path.exists(D+'/'+n): os.symlink(os.path.realpath(S+'/vnew/'+n),D+'/'+n)
shutil.copyfile(S+'/vnew/textures.pack',D+'/textures.pack'); shutil.copyfile(S+'/vnew/sounds.pack',D+'/sounds.pack')
f=open(D+'/textures.pack','r+b'); n=struct.unpack('<4s3I',f.read(16))[2]; R=[list(struct.unpack('<qI8H4BIIQ',f.read(48))) for _ in range(n)]
# the largest stored size of one flat sheet: a rectangle of a quarter of its width and height becomes one dark colour
c=[(r[8]*r[9],i) for i,r in enumerate(R) if r[10]==5 and r[14]!=r[15] and 400<r[8]<700 and 400<r[9]<700 and (r[13]&15)==0]; i=sorted(c)[len(c)//2][1]; r=R[i]; f.seek(r[16]); d=bytearray(lz4.block.decompress(f.read(r[14]),uncompressed_size=r[15])); w,h=r[8],r[9]; p=(len(d)-1024)//h; q=np.frombuffer(bytes(d[1024:]),np.uint8).reshape(h,p).copy(); pal=np.frombuffer(bytes(d[:1024]),np.uint8).reshape(256,4).astype(int); dark=int((pal[:,:3].sum(1)-pal[:,3]*2).argmin()); q[h//3:h//3+h//4,w//3:w//3+w//4]=dark; z=lz4.block.compress(bytes(d[:1024])+q.tobytes(),store_size=False); f.seek(0,2); at=f.tell(); f.write(z); r[14],r[16]=len(z),at; f.seek(16+48*i); f.write(struct.pack('<qI8H4BIIQ',*r)); f.close(); print('changed picture row',i,(w,h),'dark colour',pal[dark])
s=open(D+'/sounds.pack','r+b'); s.seek(16+40*500); row=bytearray(s.read(40)); row[0:8]=struct.pack('<q',987654321); s.seek(16+40*500); s.write(row); s.close()
