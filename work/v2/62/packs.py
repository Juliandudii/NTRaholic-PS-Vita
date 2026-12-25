import struct, numpy as np, lz4.block, sys
S='/tmp/claude-0/s/686048721286/scratchpad/'; A,B=(np.memmap(S+d+'/textures.pack',np.uint8,'r') for d in ('vdata','vnew')); n=struct.unpack_from('<I',bytes(A[8:12]))[0]; part,parts=int(sys.argv[1]),int(sys.argv[2])
def px(P,i):
    e=struct.unpack_from("<qIHHHHHHHHBBBBIIQ",bytes(P[16+48*i:64+48*i])); w,h,k=e[8],e[9],e[10]; b=np.frombuffer(lz4.block.decompress(bytes(P[e[16]:e[16]+e[14]]),uncompressed_size=e[15]),np.uint8)
    if k==0: return e,b.reshape(h,w,4)
    if k==4: return e,np.repeat(b.reshape(h,w,1),4,2)
    m={5:256,6:16}[k]; pal=b[:m*4].reshape(m,4); q=b[m*4:]
    if k==6: q=np.stack([q>>4,q&15],1).reshape(h,-1)[:,:w].ravel()
    return e,pal[q].reshape(h,w,4)
rows=[]
for i in range(part,n,parts):
    ea,a=px(A,i); eb,b=px(B,i)
    if a.shape!=b.shape: rows.append((i,'SHAPE')); continue
    d=a.astype(np.int16)-b; s=float(np.sqrt((d*d).mean())); near=(a[...,3]>=227)&(a[...,3]<255); full=(b[...,3]==255); rows.append((i,ea[1],ea[0],a.shape[1],a.shape[0],s,int(np.abs(d).max()),int(near.sum()),int((near&full).sum()),int((b[...,3]>0).sum()),float(np.abs(d[...,3]).mean())))
np.save(S+'v2/62/packs%d.npy'%part,np.array([r for r in rows if len(r)>2],float)); print(part,len(rows),'shape changes',sum(len(r)==2 for r in rows))
