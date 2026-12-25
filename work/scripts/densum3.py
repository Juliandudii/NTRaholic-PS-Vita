import sys,zlib,json,collections
S='/tmp/claude-0/s/686048721286/scratchpad/'
names={(zlib.crc32(t['file'].lower().encode()),t['pid']):t for t in json.load(open(S+'textures.json'))}
for f in sys.argv[1:]:
    v=[]
    for l in open(f):
        c=l.rstrip('\n').split('\t'); big,avg,lo,hi,an=map(float,c[9:14])
        if big>1500 and c[8]!='menu' : v.append((avg,lo,hi,int(big),names.get((int(c[0]),int(c[1])),{}).get('name','?')[:30],c[2]+'x'+c[3],c[4]+'x'+c[5],c[8][:12]))
    v.sort(); a=[x[0] for x in v]; print(f.split('/')[-1],len(v),'pictures; 5/25/50/75/95 %:',[round(a[int(q*(len(a)-1))],2) for q in (.05,.25,.5,.75,.95)])
    for x in v[:7]+v[-5:]: print('   %.2f (%.2f-%.2f)'%x[:3],*x[3:])
