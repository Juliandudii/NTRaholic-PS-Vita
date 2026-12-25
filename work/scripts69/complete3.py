# complete3.py: is every cut-out (Sprite) of the game covered by a stored part of its picture? And who uses the pictures with visible points outside of all parts? Numbers only
import struct,sys,os,zlib,collections
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import numpy as np, convert, UnityPy
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip()
f=open(S+'/vnew/textures.pack','rb'); head=f.read(16); n=struct.unpack('<3I',head[4:])[1]; tab=f.read(48*n); rows=collections.defaultdict(list); low={q.lower():q for q in convert.FILES}
for i in range(n):
    pid,file,w,h,x,y,cw,ch,vw,vh,fmt,filt,wrap,z,cs,size,off=struct.unpack('<qI8H4BIIQ',tab[i*48:i*48+48]); rows[(file,pid)].append((x,y,cw or w,ch or h,vw,vh,z&15))
table=convert.sizes(); parts=collections.defaultdict(list)
for (file,pid),ps in table.items():
    for owner,number,rates,flags,x,y,cw,ch in ps: parts[(convert.FILES[file],pid)].append((convert.FILES[owner],number,x,y,cw,ch))
env=UnityPy.load(*[os.path.join(G,q) for q in convert.FILES]); crc=lambda s: zlib.crc32(s.lower().encode())
want={('resources.assets',p) for p in (452,815,2034,3182,825,756)}|{('sharedassets2.assets',p) for p in (6,7)}|{(convert.FILES[13],p) for p in (6,7)}
bad=0; tot=0; none=0; use=collections.Counter(); out=[]
for af in env.assets if hasattr(env,'assets') else env.files.values():
    name=os.path.basename(af.name); 
    if name not in convert.FILES: continue
    ext=[os.path.basename(e.path) for e in af.externals]
    for o in af.objects.values():
        if o.type.name!='Sprite': continue
        d=o.read(); t=d.m_RD.texture; tf=name if t.m_FileID==0 else ext[t.m_FileID-1]; r=d.m_RD.textureRect; key=(tf,t.m_PathID); tot+=1
        if t.m_PathID==0: none+=1; continue
        have=rows.get((crc(name),o.path_id),[])+rows.get((crc(tf),t.m_PathID),[]); ok=any(x<=r.x+.51 and y<=r.y+.51 and x+cw>=r.x+r.width-.51 and y+ch>=r.y+r.height-.51 for x,y,cw,ch,_,_,_ in have)
        if key in want: use[key]+=1; out.append((key,name,o.path_id,tuple(round(v,1) for v in (r.x,r.y,r.width,r.height)),ok,[q[:4] for q in have][:3]))
        if not ok: bad+=1; print('not covered',name,o.path_id,key,tuple(round(v,1) for v in (r.x,r.y,r.width,r.height)),have[:3]) if bad<=20 else None
print('cut-outs',tot,'without a picture of their own',none,'not covered by a stored part',bad); print('uses',dict(use))
for q in out:
    if q[0][1] not in (6,7,756): print(q)
