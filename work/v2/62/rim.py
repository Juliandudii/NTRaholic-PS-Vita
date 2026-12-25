import sys, struct, numpy as np, zlib, glob
S='/tmp/claude-0/s/686048721286/scratchpad/'; sys.dont_write_bytecode=True; sys.path.insert(0,S+'v2/new/conv63'); import convert as cv
pack=open(S+'vdata/textures.pack','rb').read(); data=cv.find_data(S+'game/NTRaholic'); names={zlib.crc32(n.lower().encode()):n for n in cv.FILES}; P={}
for f in glob.glob(S+'v2/62/parts2/*.parts'):
    for l in open(f):
        v=l.split(None,12)
        if v[7]!='1': continue
        k=(int(v[0]),int(v[1])); s=np.array(v[8:12],float); o=P.setdefault(k,[int(v[2]),int(v[3]),s.copy(),np.array(v[12].split(),float).reshape(-1,2)]); o[2][:2]=np.minimum(o[2][:2],s[:2]); o[2][2:]=np.maximum(o[2][2:],s[2:])
for k,(slot,tris,seen,uv) in sorted(P.items(),key=lambda e:e[1][0]):
    e=struct.unpack_from("<qIHHHHHHHHBBBBIIQ",pack,16+48*slot); w,h,wrap,px=cv.pixels(data,names[e[1]],e[0]); a=px[:,:,3]; x0,y0=uv.min(0)*(w,h); x1,y1=uv.max(0)*(w,h); axis=len(set(np.round(uv[:,0],4)))==2 and len(set(np.round(uv[:,1],4)))==2
    if not axis: print('%08x part %d turned, corners'%k,(uv*(w,h)).round(1).tolist()); continue
    X0,Y0,X1,Y1=int(np.floor(x0)),int(np.floor(y0)),int(np.ceil(x1)),int(np.ceil(y1)); out=[]
    for d in range(-6,7):
        side=[]
        for name,sl in (('l',(slice(Y0+8,Y1-8),X0-d)),('r',(slice(Y0+8,Y1-8),X1-1+d)),('b',(Y0-d,slice(X0+8,X1-8))),('t',(Y1-1+d,slice(X0+8,X1-8)))):
            try: r=a[sl]
            except IndexError: side.append('--'); continue
            side.append('%.2f'%(r>=250).mean() if d<=0 else ('%.2f'%(r>0).mean()))
        out.append('%+d:%s'%(d,'/'.join(side)))
    print('%08x part %d %dx%d rect %.1f %.1f %.1f %.1f seen margins %.1f %.1f %.1f %.1f | share solid (inside) or painted (outside) l/r/b/t: %s'%(k[0],k[1],w,h,x0,y0,x1,y1,seen[0]*w-x0,seen[1]*h-y0,x1-seen[2]*w,y1-seen[3]*h,' '.join(out)))
