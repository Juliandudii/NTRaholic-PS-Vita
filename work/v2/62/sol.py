import sys, struct, numpy as np, lz4.block
S='/tmp/claude-0/s/686048721286/scratchpad/'; pack=open(S+'vdata/textures.pack','rb').read()
def look(slot):
    e=struct.unpack_from("<qIHHHHHHHHBBBBIIQ",pack,16+48*slot); pid,file,w,h,x,y,cw,ch,vw,vh,kind,smooth,wrap,only,packed,size,at=e; b=np.frombuffer(lz4.block.decompress(pack[at:at+packed],uncompressed_size=size),np.uint8); n={5:256,6:16}.get(kind)
    if kind==0: a=b.reshape(vh,vw,4)
    else:
        pal=b[:n*4].reshape(n,4); i=b[n*4:]
        if kind==6: i=np.stack([i>>4,i&15],1).reshape(vh,-1)[:,:vw].ravel()
        a=pal[i].reshape(vh,vw,4)
    return a,(w,h,x,y,cw,ch,vw,vh,kind,only)
for f,cmd in (('hot_spring_story4_1593','38'),('hot_spring_story6_1241','20'),('lilith_fun_3_1008','63'),('lilith_fun_1_821','62'),('hot_spring_story3_1864','49')):
    for l in open(S+'v2/62/cov/%s.txt'%f):
        v=l.split()
        if v[0]!='L' or v[1]!=cmd: continue
        q=np.array(v[13:],np.float32).reshape(-1,5); slot=int(v[4]); a,info=look(slot); H,W=a.shape[:2]; x0,x1=q[:,2].min()*W,q[:,2].max()*W; y0,y1=q[:,3].min()*H,q[:,3].max()*H; r=a[int(y0):int(y1)+1,int(x0):int(x1)+1,3]
        lo=r<250; ys,xs=np.nonzero(lo); print(f,'part',v[2],'slot',slot,info,'on screen x %.0f..%.0f y %.0f..%.0f'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()),'area in the picture %d x %d'%(r.shape[1],r.shape[0]),'below 250: %.4f'%lo.mean(),'min',r.min(),'where x',(xs.min(),xs.max()) if len(xs) else None,'y',(ys.min(),ys.max()) if len(ys) else None,'values',dict(zip(*[t.tolist() for t in np.unique(r[lo]//10*10,return_counts=True)])))
        inner=r[2:-2,2:-2]; print('   without 2 pixels at the border: min',inner.min(),'below 250: %.5f'%(inner<250).mean(),'below 240: %.5f'%(inner<240).mean(),'below 230: %.5f'%(inner<230).mean())
