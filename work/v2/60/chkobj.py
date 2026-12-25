import struct, os, lz4.block
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip(); d=open('/tmp/claude-0/s/686048721286/scratchpad/vdata/objects.pack','rb').read()
m,v,nf,np_=struct.unpack_from('<4sIII',d,0); F=[struct.unpack_from('<48sII',d,16+56*i) for i in range(nf)]; P=[struct.unpack_from('<II',d,16+56*nf+8*i) for i in range(np_)]; assert P[-1][0]+P[-1][1]==len(d)
for name,size,first in F:
    name=name.rstrip(b'\0').decode(); out=bytearray(); k=first
    while len(out)<size:
        at,n=P[k]; raw=min(16384,size-len(out)); z=d[at:at+n]; out+= z if n==raw else lz4.block.decompress(z,uncompressed_size=raw); k+=1
    src=next(p for p in (os.path.join(G,name),os.path.join(G,'Resources',name)) if os.path.exists(p)); o=open(src,'rb').read(); assert len(o)==len(out)
    import numpy as np; diff=int((np.frombuffer(o,np.uint8)!=np.frombuffer(bytes(out),np.uint8)).sum()); print('%-28s %9d bytes, %d changed'%(name,size,diff)) if diff else None
print('ok',nf,'files',np_,'pieces')
