S=/tmp/claude-0/s/686048721286/scratchpad
$S/venv/bin/python -I - <<'P'
import sys,zlib; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts')
from classify import *
n=0
with open(S+'v2/measure/pictures.txt','w') as f:
    for k,t in D.names.items():
        if not t['w'] or t['fmt']=='Alpha8': continue
        q=(t['file'],t['pid']); u=bool(ref.get(q)); n+=u; f.write(f"{zlib.crc32(t['file'].lower().encode())} {t['pid']} {t['w']} {t['h']} {int(u)}\n")
print(n,'used by others'); print({q:sorted(ref.get(q,[])) for q in (('sharedassets7.assets',3),('sharedassets7.assets',5),('sharedassets7.assets',6),('sharedassets2.assets',6),('sharedassets2.assets',7),('resources.assets',756))})
P
$S/venv/bin/python -I /home/user/ntraholic-vita-port/port/assets/picture_sizes.py $S/v2/measure $S/v2/pictures.tsv
$S/venv/bin/python -I - <<'P'
import collections,numpy as np,json
S='/tmp/claude-0/s/686048721286/scratchpad/'; tx={(t['file'],t['pid']):t for t in json.load(open(S+'textures.json'))}
FILES=["globalgamemanagers","globalgamemanagers.assets","resources.assets"]+[f"level{i}" for i in range(8)]+[f"sharedassets{i}.assets" for i in range(8)]
tot=0;up=0;upn=0;sc=[];big=[]
for l in open(S+'v2/pictures.tsv'):
    if l[0]=='#': continue
    c=l.split('\t')
    if c[0]=='T': s=float(c[3]); w,h=int(c[7]),int(c[8]); t=tx[(FILES[int(c[1])],int(c[2]))]; w=w or t['w']; h=h or t['h']
    else: s=float(c[5]); w,h=int(c[8]),int(c[9])
    a=w*h*s*s; tot+=a; sc.append(s); big.append((a,w,h,s,c[0],c[1],c[2]))
    if s>1.01: up+=a; upn+=1
print('stored MPix %.0f, enlarged %d pictures %.0f MPix'%(tot/1e6,upn,up/1e6),'scales',np.percentile(sc,[1,10,25,50,75,90,99]).round(2)); big.sort(reverse=True); print([(round(b[0]/1e6,1),b[1:]) for b in big[:24]])
P
