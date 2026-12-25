# pictures stored smaller than the original although they are shown larger than stored somewhere
import glob,collections,json,zlib
S='/tmp/claude-0/s/686048721286/scratchpad/'
FILES=["globalgamemanagers","globalgamemanagers.assets","resources.assets"]+[f"level{i}" for i in range(8)]+[f"sharedassets{i}.assets" for i in range(8)]
crc={zlib.crc32(n.lower().encode()):i for i,n in enumerate(FILES)}
names={(zlib.crc32(t['file'].lower().encode()),t['pid']):t for t in json.load(open(S+'textures.json'))}
sc={}; sheet=collections.defaultdict(list)
for l in open('/home/user/ntraholic-vita-port/converter/pictures.tsv'):
    c=l.rstrip('\n').split('\t')
    if c[0]=='T': sc[(int(c[1]),int(c[2]))]=float(c[3])
    elif c[0]=='S': sheet[(int(c[3]),int(c[4]))].append(float(c[5]))
r={}
for f in glob.glob(S+'v2/dens5/*.tsv')+glob.glob(S+'v2/dens4/*.tsv'):
    for l in open(f):
        c=l.rstrip('\n').split('\t'); q=int(c[0])
        if q not in crc: continue
        k=(crc[q],int(c[1])); w,h=int(c[2]),int(c[3]); big,avg,lo,hi=map(float,c[9:13]); fr=int(c[14])
        s=sc.get(k) or (min(sheet[k]) if sheet.get(k) else None)
        if not s: continue
        e=r.setdefault(k,dict(w=w,h=h,s=s,bad=0,all=0,big=0,worst=9,runs=0,n=names.get((q,int(c[1])),{}).get('name','?'),sheet=k in sheet,small=0,hi=0))
        e['all']+=fr; e['hi']=max(e['hi'],avg)
        if avg<.95 and s<.9: e['bad']+=fr; e['big']=max(e['big'],big); e['worst']=min(e['worst'],avg); e['runs']+=1
if __name__=='__main__':
    v=[(k,e) for k,e in r.items() if e['bad']>=20 and e['big']>400]; v.sort(key=lambda x:-x[1]['big']*min(1,.95-x[1]['worst'])); extra=0
    for k,e in v:
        want=min(1,e['s']*1.05/e['worst']); extra+=e['w']*e['h']*(want**2-e['s']**2)
        print(k,e['n'][:30],'orig %dx%d scale %.3f'%(e['w'],e['h'],e['s']),'worst %.2f'%e['worst'],'area %d'%e['big'],'frames %d of %d'%(e['bad'],e['all']),'largest dens %.2f'%e['hi'],'sheet' if e['sheet'] else '','want %.2f'%want)
    print(len(v),'pictures, %.1f million pixels more'%(extra/1e6))
