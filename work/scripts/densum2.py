import glob,collections,json,zlib,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'
names={(zlib.crc32(t['file'].lower().encode()),t['pid']):t for t in json.load(open(S+'textures.json'))}
d={}
for f in glob.glob(S+'v2/dens2/*.tsv'):
    for l in open(f):
        c=l.rstrip('\n').split('\t'); k=(int(c[0]),int(c[1])); w,h,vw,vh,fmt,filt=map(int,c[2:8]); big,avg,lo,hi,an=map(float,c[9:14]); fr=int(c[14])
        e=d.setdefault(k,dict(w=w,h=h,vw=vw,vh=vh,fmt=fmt,sc=collections.Counter(),big=0,lo=1e9,hi=0,s=0,n=0,an=0)); e['sc'][c[8]]+=fr; e['big']=max(e['big'],big); e['lo']=min(e['lo'],lo); e['hi']=max(e['hi'],hi); e['s']+=avg*fr*big; e['n']+=fr*big; e['an']+=an*fr*big
for e in d.values(): e['avg']=e['s']/max(e['n'],1e-9); e['an']/=max(e['n'],1e-9)
if __name__=='__main__':
    lo,hi=float(sys.argv[1]),float(sys.argv[2]); n=0
    for k,e in sorted(d.items(),key=lambda x:x[1]['avg']):
        if lo<=e['avg']<hi and e['big']>1500:
            t=names.get(k,{}); n+=1; print('%.2f (%.2f-%.2f)'%(e['avg'],e['lo'],e['hi']),'area',int(e['big']),'orig',e['w'],e['h'],'stored',e['vw'],e['vh'],'fmt',e['fmt'],t.get('name','?')[:44],k[1],dict(e['sc'].most_common(2)))
    print(n)
