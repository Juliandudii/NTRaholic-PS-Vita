# burst.py: how many bytes of pictures turn up in one frame in the recorded runs (frame >= 470), worst moments
import glob,struct,collections,os
S='/tmp/claude-0/s/686048721286/scratchpad/'
d=open(S+'vdata/textures.pack','rb'); m,v,n,s=struct.unpack('<4sIII',d.read(16)); E=[struct.unpack('<qIHHHHHHHHBBBBIIQ',d.read(48)) for _ in range(n)]
W=[]; hist=collections.Counter()
for f in glob.glob(S+'v2/60/ord/*.ord'):
    have=set(); by=collections.defaultdict(list)
    for l in open(f):
        if l[0]=='p': continue
        i,t=map(int,l.split())
        if i<n and i not in have: have.add(i); by[t].append(i)
    for t,v in by.items():
        if t<470: continue
        r=sum(E[i][15] for i in v); W.append((r,len(v),os.path.basename(f)[:-4],t)); hist[min(20,r//250000)]+=1
W.sort(reverse=True)
for r,k,f,t in W[:28]: print('%.2f MB in %d pictures  %s frame %d'%(r/1e6,k,f,t))
print(' '.join('%.2f:%d'%(b*.25,hist[b]) for b in sorted(hist)))
