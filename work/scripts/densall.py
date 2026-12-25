# how sharp every picture is stored compared with how large it is shown, over all runs
import glob,collections,json,zlib,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'
names={(zlib.crc32(t['file'].lower().encode()),t['pid']):t for t in json.load(open(S+'textures.json'))}
d={}
for f in sum((glob.glob(S+p) for p in (sys.argv[2:] or ['v2/dens4/*.tsv','v2/dens5/*.tsv'])),[]):
    for l in open(f):
        c=l.rstrip('\n').split('\t'); k=(int(c[0]),int(c[1])); w,h,vw,vh,fmt,filt=map(int,c[2:8]); big,avg,lo,hi,an=map(float,c[9:14]); fr=int(c[14])
        e=d.setdefault(k,dict(w=w,h=h,vw=vw,vh=vh,fmt=fmt,sc=collections.Counter(),big=0,lo=1e9,hi=0,s=0,n=0)); e['sc'][c[8]]+=fr; e['big']=max(e['big'],big); e['lo']=min(e['lo'],lo); e['hi']=max(e['hi'],hi); e['s']+=avg*fr; e['n']+=fr
for e in d.values(): e['avg']=e['s']/max(e['n'],1e-9)
if __name__=='__main__':
    mn=float(sys.argv[1]) if len(sys.argv)>1 else 300
    v=[e for e in d.values() if e['big']>mn]; print(len(d),'pictures,',len(v),'larger than',mn)
    bins=[0,.5,.8,.95,1.05,1.15,1.25,1.4,1.6,1.8,2.2,3,99]; h=collections.Counter()
    for e in v:
        for a,b in zip(bins,bins[1:]):
            if a<=e['avg']<b: h[(a,b)]+=1
    for a,b in zip(bins,bins[1:]): print('%.2f to %.2f: %d'%(a,b,h[(a,b)]))
