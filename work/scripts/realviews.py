# real views only (all stories, replays, menus): original pixels per screen pixel, weighted by frames; and stored ones with a table
import glob,collections,json,zlib,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'; tab=sys.argv[1]; limit=float(sys.argv[2]); area=float(sys.argv[3])
FILES=["globalgamemanagers","globalgamemanagers.assets","resources.assets"]+[f"level{i}" for i in range(8)]+[f"sharedassets{i}.assets" for i in range(8)]
crc={zlib.crc32(n.lower().encode()):i for i,n in enumerate(FILES)}; names={(FILES.index(t['file']),t['pid']):t for t in json.load(open(S+'textures.json')) if t['file'] in FILES}
sc={}
for l in open(tab):
    c=l.rstrip('\n').split('\t')
    if c[0]=='T': sc[(int(c[1]),int(c[2]))]=float(c[3])
v=collections.defaultdict(list)
for f in glob.glob(S+'v2/measure/close/*.tsv'):
    for l in open(f):
        c=l.rstrip('\n').split('\t')
        if int(c[0]) not in crc: continue
        k=(crc[int(c[0])],int(c[1])); s=sc.get(k)
        if s: v[k].append((float(c[10]),int(c[14]),float(c[9]),c[8],f.split('/')[-1]))
out=[]
for k,e in v.items():
    s=sc[k]; big=[x for x in e if x[0]*s>limit and x[1]>=20 and x[2]>area]; fr=sum(x[1] for x in e)
    if big:
        b=max(big,key=lambda x:x[0]); out.append((sum(x[1]*x[2] for x in big),k,names.get(k,{}).get('name','?'),'scale %.2f'%s,'stored max %.1f'%(b[0]*s),'min %.2f'%(min(x[0] for x in e)*s),'frames %d of %d'%(sum(x[1] for x in big),fr),'triangle %d'%max(x[2] for x in big),b[4],b[3]))
out.sort(reverse=True); print(len(out))
for o in out[:int(sys.argv[4])]: print(*o[1:])
