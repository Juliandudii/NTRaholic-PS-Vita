import glob,collections,json,zlib,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'
names={(zlib.crc32(t['file'].lower().encode()),t['pid']):t for t in json.load(open(S+'textures.json'))}
d={}
for f in glob.glob(S+'v2/dens/*.tsv'):
    for l in open(f):
        c=l.rstrip('\n').split('\t'); k=(int(c[0]),int(c[1])); w,h,vw,vh,fmt,filt=map(int,c[2:8]); sc=c[8]; big,avg,lo,hi,an=map(float,c[9:14]); fr=int(c[14])
        e=d.setdefault(k,{'w':w,'h':h,'vw':vw,'vh':vh,'fmt':fmt,'filt':filt,'sc':collections.Counter(),'big':0,'lo':1e9,'hi':0,'s':0,'n':0,'an':0})
        e['sc'][sc]+=fr; e['big']=max(e['big'],big); e['lo']=min(e['lo'],lo); e['hi']=max(e['hi'],hi); e['s']+=avg*fr*big; e['n']+=fr*big; e['an']+=an*fr*big
for e in d.values(): e['avg']=e['s']/max(e['n'],1e-9); e['an']/=max(e['n'],1e-9); e['px']=e['avg']*e['vw']/e['w']; e['py']=e['avg']*e['vh']/e['h']
if __name__=='__main__':
    print(len(d),'pictures seen of',len(names))
    def h(v,b):
        c=collections.Counter()
        for x in v: c[next((i for i,y in enumerate(b) if x<y),len(b))]+=1
        return [c[i] for i in range(len(b)+1)]
    b=[.25,.4,.55,.7,.85,1,1.2,1.5,2,3,5]
    print('limits                 ',b); print('PC pixels per Vita pixel',h([e['avg'] for e in d.values()],b)); print('port, horizontally      ',h([e['px'] for e in d.values()],b)); print('port, vertically        ',h([e['py'] for e in d.values()],b))
    r=[max(e['px'],e['py'])/min(e['px'],e['py']) for e in d.values()]; print('stretched differently by more than 10/25/50 %:',sum(x>1.1 for x in r),sum(x>1.25 for x in r),sum(x>1.5 for x in r))
    for s in ('menu','nightmarket','home scene_ryunosuke','balcony','delivery','galaxy_battle','hot_spring'):
        v=[e for e in d.values() if e['sc'].get(s,0)>0 and e['big']>1500]; print(s,len(v),'port sharpness 10/50/90 %:',[round(sorted(min(e['px'],e['py']) for e in v)[int(q*(len(v)-1))],2) for q in (.1,.5,.9)] if v else '-','PC',[round(sorted(e['avg'] for e in v)[int(q*(len(v)-1))],2) for q in (.1,.5,.9)] if v else '-')
