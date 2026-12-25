import sys, struct, numpy as np, lz4.block, collections, zlib
S='/tmp/claude-0/s/686048721286/scratchpad/'; sys.dont_write_bytecode=True; sys.path.insert(0,S+'v2/new/conv63'); import convert as cv
pack=open(S+'vdata/textures.pack','rb').read(); data=cv.find_data(S+'game/NTRaholic'); names={zlib.crc32(n.lower().encode()):n for n in cv.FILES}
want=[(0x75d812e5,225),(0x75d812e5,80),(0x69f4c3e2,111),(0x69f4c3e2,101),(0x69f4c3e2,100),(0x69f4c3e2,110),(0x5e8c0360,1),(0x69f4c3e2,107)]; seen={}
import glob
for f in glob.glob(S+'v2/62/parts2/story_*.5.parts')+glob.glob(S+'v2/62/parts2/replay_*.5.parts'):
    for l in open(f):
        v=l.split(None,12); k=(int(v[0]),int(v[1]))
        if k in want and len(v)>12: seen[k]=(int(v[2]),np.array(v[12].split(),float).reshape(-1,2))
for k in want:
    if k not in seen: print('%08x %d not seen'%k); continue
    slot,uv=seen[k]; e=struct.unpack_from("<qIHHHHHHHHBBBBIIQ",pack,16+48*slot); w,h,wrap,px=cv.pixels(data,names[e[1]],e[0]); b=np.frombuffer(lz4.block.decompress(pack[e[16]:e[16]+e[14]],uncompressed_size=e[15]),np.uint8); a=b[:1024].reshape(256,4)[:,3][b[1024:]].reshape(e[9],e[8])
    x0,y0=uv.min(0); x1,y1=uv.max(0); O=px[int(y0*h):int(y1*h),int(x0*w):int(x1*w),3]; A=a[int(y0*e[9]):int(y1*e[9]),int(x0*e[8]):int(x1*e[8])]
    sh=lambda m:' '.join('%s %.4f'%(n,((m>=lo)&(m<=hi)).mean()) for n,lo,hi in (('0',0,0),('1-2',1,2),('3-5',3,5),('6-15',6,15),('16-60',16,60),('61+',61,255)))
    cells=lambda m,t:' '.join('%d:%.2f'%(n,np.mean([[(m[j*m.shape[0]//n:(j+1)*m.shape[0]//n+1,i*m.shape[1]//n:(i+1)*m.shape[1]//n+1]>t).any() for i in range(n)] for j in range(n)])) for n in (16,32,64))
    print('%08x part %d slot %d format uv %s | original %s | stored %s | squares stored >0: %s >3: %s >8: %s'%(k[0],k[1],slot,O.shape,sh(O),sh(A),cells(A,0),cells(A,3),cells(A,8)))
