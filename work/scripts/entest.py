import sys,time,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import getpic as g, pictures as P; from upx import up2
p=P.premultiply(g.get('sharedassets2.assets',6)[420:670,1110:1330]); a=P.enlarge(p); b=(up2(p.astype(np.float32))+.5).astype(np.uint8); d=np.abs(a.astype(int)-b); print('largest difference to the first version',d.max(),float((d>3).mean()))
p=P.premultiply(g.get('sharedassets2.assets',6)[3000:4096,2560:4096]); t=time.time(); a=P.enlarge(p); print(p.shape,'enlarge %.2f s'%(time.time()-t)); t=time.time(); k,w,h,o=P.store(p,1.6); print('store %.2f s'%(time.time()-t),k,w,h,len(o))
for box in ((0,2080,1280,1090),(1280,1100,1000,850),(0,3180,1300,916)): t=time.time(); q=P.premultiply(g.get('sharedassets2.assets',6)[box[1]:box[1]+box[3],box[0]:box[0]+box[2]]); k,w,h,o=P.store(q,1.6); print(box,'->',k,w,h,len(o),'%.2f s'%(time.time()-t))
