# the old and the new way to reduce to 256 colours: error, solidity, time; numbers only
import sys, time, importlib.util, numpy as np, zlib, struct
S='/tmp/claude-0/s/686048721286/scratchpad/'; sys.dont_write_bytecode=True
def load(d,name):
    for m in ('pictures','redraw','outlines','walker','convert'): sys.modules.pop(m,None)
    sys.path.insert(0,d); import pictures as p, convert as c; sys.path.pop(0); return p,c
old,cv=load('/home/user/ntraholic-vita-port/converter','old'); new,cn=load(S+'v2/new/conv63','new')
data=cv.find_data(S+'game/NTRaholic'); pack=open(S+'vdata/textures.pack','rb').read(); names={zlib.crc32(n.lower().encode()):n for n in cv.FILES}
for slot in [int(x) for x in sys.argv[1:]]:
    e=struct.unpack_from("<qIHHHHHHHHBBBBIIQ",pack,16+48*slot); w,h,wrap,px=cv.pixels(data,names[e[1]],e[0]); 
    if e[6]: px=px[e[5]:e[5]+e[7],e[4]:e[4]+e[6]]
    px=old.premultiply(px); px=old.scale(px,e[8],e[9]); a=px[:,:,3]; out=[]
    for p in (old,new):
        t=time.time(); pal,idx,_=p.quantise(px); t=time.time()-t; r=pal[idx]; m=a==255; d=r.astype(int)-px.astype(int); q=lambda v:np.sqrt((v.astype(float)**2).mean())
        b=lambda v:(v[:-1,:-1]+v[1:,:-1]+v[:-1,1:]+v[1:,1:])/4
        out.append('%.1f s, solid pixels that stay solid %.4f, least %d, error colour %.2f alpha %.2f, blurred %.2f, in solid areas %.2f, solid entries %d'%(t,(r[:,:,3][m]==255).mean() if m.any() else 1,r[:,:,3][m].min() if m.any() else -1,q(d[:,:,:3]),q(d[:,:,3]),q(b(d.astype(float))),q(d[m]) if m.any() else 0,(pal[:,3]==255).sum()))
    print(slot,px.shape[1],px.shape[0],'solid share %.2f'%(a==255).mean()); print('   old',out[0]); print('   new',out[1])
