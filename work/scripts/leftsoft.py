import glob,collections,json,zlib,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'
FILES=["globalgamemanagers","globalgamemanagers.assets","resources.assets"]+[f"level{i}" for i in range(8)]+[f"sharedassets{i}.assets" for i in range(8)]
crc={zlib.crc32(n.lower().encode()):i for i,n in enumerate(FILES)}; names={(FILES.index(t['file']),t['pid']):t for t in json.load(open(S+'textures.json')) if t['file'] in FILES}
d={}
for f in glob.glob(S+'v2/dens4/*.tsv')+glob.glob(S+'v2/dens6/*.tsv'):
    for l in open(f):
        c=l.rstrip('\n').split('\t'); fr=int(c[14])
        if int(c[0]) not in crc or float(c[9])<300: continue
        k=(crc[int(c[0])],int(c[1])); w,h,vw,vh=map(int,c[2:6]); e=d.setdefault(k,dict(w=w,h=h,vw=vw,vh=vh,n=0,s=0,big=0,where=collections.Counter())); e['n']+=fr; e['s']+=fr*float(c[10]); e['big']=max(e['big'],float(c[9])); e['where'][f.split('/')[-1][:-4]]+=fr
lo,hi=float(sys.argv[1]),float(sys.argv[2])
for k,e in sorted(d.items(),key=lambda x:x[1]['s']/x[1]['n']):
    a=e['s']/e['n']
    if lo<=a<hi: print('%.2f'%a,k,names.get(k,{}).get('name'),'game %dx%d'%(e['w'],e['h']),'stored %dx%d'%(e['vw'],e['vh']),'frames',e['n'],'triangle %d'%e['big'],e['where'].most_common(1)[0][0])
