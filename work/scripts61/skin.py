# share of skin-coloured pixels of the people's sprites, by the object that shows them (numbers only)
import sys, collections; sys.path[:0]=['/tmp/claude-0/s/686048721286/scratchpad/scripts','/home/user/ntraholic-vita-port/converter']
import getpic, numpy as np, zlib, re
S='/tmp/claude-0/s/686048721286/scratchpad/'
F=["globalgamemanagers","globalgamemanagers.assets","resources.assets"]+[f"level{i}" for i in range(8)]+[f"sharedassets{i}.assets" for i in range(8)]; crc={zlib.crc32(n.encode()):n for n in F}
cut={}
for l in open('/home/user/ntraholic-vita-port/converter/pictures.tsv'):
    c=l.split()
    if c[0]=='S': cut[F[int(c[1])],int(c[2])]=(F[int(c[3])],int(c[4]),[int(v) for v in c[6:10]])
cache={}
def pic(k):
    if k in cut: f,p,(x,y,w,h)=cut[k]
    else: f,p=k; x=y=w=h=0
    if (f,p) not in cache: cache.clear(); cache[f,p]=getpic.get(f,p)[::-1]
    q=cache[f,p]; return q[y:y+h,x:x+w] if w else q
want=re.compile(sys.argv[1]); g=collections.defaultdict(list)
for s in (1,2,3,7):
    for l in open(S+'v2/measure/world/scene%d.tsv'%s):
        c=l.rstrip('\n').split('\t')
        if c[0]!='world' or not want.search(c[8]): continue
        k=(crc[int(c[1])],int(c[2])); q=pic(k).reshape(-1,4).astype(int); q=q[q[:,3]>200]
        if not len(q): continue
        r,gr,b=q[:,0],q[:,1],q[:,2]; skin=((r>150)&(r>gr+18)&(gr>b+6)&(b>70)&(r-b<110)).mean(); g[s,'/'.join(c[8].split('/')[-3:])].append((round(float(skin),2),len(np.unique(q,axis=0)),c[2],c[6]+'x'+c[7]))
for k,v in g.items(): print(k[0],k[1],len(v),'skin %.2f..%.2f'%(min(x[0] for x in v),max(x[0] for x in v)),'colours',v[0][1],'stored',v[0][3])
