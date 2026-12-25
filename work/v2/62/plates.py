import sys, struct, numpy as np, zlib, glob
S='/tmp/claude-0/s/686048721286/scratchpad/'; sys.dont_write_bytecode=True; sys.path.insert(0,S+'v2/new/conv63'); import convert as cv
pack=open(S+'vdata/textures.pack','rb').read(); data=cv.find_data(S+'game/NTRaholic'); names={zlib.crc32(n.lower().encode()):n for n in cv.FILES}; P={}
for f in glob.glob(S+'v2/62/parts2/*.parts'):
    for l in open(f):
        v=l.split(None,12)
        if v[7]!='1': continue
        k=(int(v[0]),int(v[1])); s=np.array(v[8:12],float); o=P.setdefault(k,[int(v[2]),int(v[3]),s.copy(),np.array(v[12].split(),float).reshape(-1,2),set()]); o[2][:2]=np.minimum(o[2][:2],s[:2]); o[2][2:]=np.maximum(o[2][2:],s[2:]); o[4].add(f.split('/')[-1].split('.')[0])
table=cv.sizes(); FI={n:i for i,n in enumerate(cv.FILES)}
for k,(slot,tris,seen,uv,where) in sorted(P.items(),key=lambda e:e[1][0]):
    e=struct.unpack_from("<qIHHHHHHHHBBBBIIQ",pack,16+48*slot); w,h,wrap,px=cv.pixels(data,names[e[1]],e[0]); t=table.get((FI[names[e[1]]],e[0])); x0,y0=uv.min(0)*(w,h); x1,y1=uv.max(0)*(w,h); a=px[int(seen[1]*h):int(np.ceil(seen[3]*h)),int(seen[0]*w):int(np.ceil(seen[2]*w)),3]; whole=px[int(y0):int(np.ceil(y1)),int(x0):int(np.ceil(x1)),3]
    lo=np.argwhere(a<255); r=[int(round(v)) for v in (x0,y0,x1,y1)]; dist=np.minimum.reduce([lo[:,0]+int(seen[1]*h)-r[1],lo[:,1]+int(seen[0]*w)-r[0],r[3]-1-lo[:,0]-int(seen[1]*h),r[2]-1-lo[:,1]-int(seen[0]*w)]) if len(lo) else np.zeros(0)
    axis=len(set(np.round(uv[:,0],4)))==2 and len(set(np.round(uv[:,1],4)))==2
    print('%08x part %3d %s pid %d %dx%d flags %s | %d tris, straight %d, part %s, on screen at most x %d..%d y %d..%d | not solid there: %.5f, <250 %.5f, <200 %.5f, <64 %.5f | those more than 8 pixels inside: %d of %d | in %d runs: %s'%(k[0],k[1],names[e[1]],e[0],w,h,[q[3] for q in t] if t else None,tris,axis,r,seen[0]*w,seen[2]*w,seen[1]*h,seen[3]*h,(a<255).mean(),(a<250).mean(),(a<200).mean(),(a<64).mean(),(dist>8).sum(),len(lo),len(where),','.join(sorted(where))[:90]))
