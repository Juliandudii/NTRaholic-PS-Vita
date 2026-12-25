# pictures that are shown in two very different sizes: stored pixels per screen pixel in each view, with the new table
import glob,collections,json,zlib,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'; tab=sys.argv[1]
FILES=["globalgamemanagers","globalgamemanagers.assets","resources.assets"]+[f"level{i}" for i in range(8)]+[f"sharedassets{i}.assets" for i in range(8)]
crc={zlib.crc32(n.lower().encode()):i for i,n in enumerate(FILES)}; names={(FILES.index(t['file']),t['pid']):t for t in json.load(open(S+'textures.json')) if t['file'] in FILES}
sc={}; H=collections.defaultdict(list)
for l in open(tab):
    c=l.rstrip('\n').split('\t')
    if c[0]=='T': sc[(int(c[1]),int(c[2]))]=float(c[3])
    elif c[0]=='S': H[(int(c[3]),int(c[4]))].append(float(c[5]))
v=collections.defaultdict(list)
for f in glob.glob(S+'v2/measure/runs/*.tsv')+glob.glob(S+'v2/measure/close/*.tsv'):
    for l in open(f):
        c=l.rstrip('\n').split('\t')
        if int(c[0]) not in crc: continue
        k=(crc[int(c[0])],int(c[1])); s=sc.get(k)
        if s: v[k].append((float(c[10])*s,int(c[14]),float(c[9]),c[8],int(c[2]),int(c[3])))
out=[]
for k,e in v.items():
    big=[x for x in e if x[0]>2.2 and x[1]>=20 and x[2]>30]; fr=sum(x[1] for x in e)
    if big: out.append((sum(x[1]*x[2] for x in big),k,names.get(k,{}).get('name','?'),e[0][4],e[0][5],'scale %.2f'%sc[k],'max %.1f'%max(x[0] for x in big),'min %.2f'%min(x[0] for x in e if x[1]>=10 or x[0]>0),'frames %d of %d'%(sum(x[1] for x in big),fr),'triangle %d'%max(x[2] for x in big),collections.Counter(x[3] for x in big).most_common(1)[0][0]))
out.sort(reverse=True); print(len(out))
for o in out[:int(sys.argv[2])]: print(*o[1:])
