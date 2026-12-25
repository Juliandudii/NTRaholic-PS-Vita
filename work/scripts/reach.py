import re,sys,glob,collections
S='/tmp/claude-0/s/686048721286/scratchpad/'
names={}
for l in open(S+'v2/60/pages.nm'):
    a,_,n=l.split(None,2); names[int(a,16)&0xfff]=n.strip().replace('(float)','')
c=collections.Counter(); ex={}
for f in glob.glob(S+sys.argv[1]):
    for l in open(f,errors='replace'):
        m=re.match(r'\[reach\] (.*) (\d+) (-?\d+),(-?\d+) (\d+)x(\d+): (small|beside the screen|covered by (-?\d+),(-?\d+) (\d+)x(\d+))',l)
        if not m: continue
        sc,mk,x,y,w,h=m[1],int(m[2]),*map(int,m.groups()[2:6]); pg=names.get(mk//16&0xfff,'-' if not mk else '?%x'%(mk//16&0xfff))
        k=(pg,f'{w}x{h}',m[7].split()[0]+(f' by {m[10]}x{m[11]}' if m[10] else '')); c[k]+=1; ex.setdefault(k,(sc,x,y,m[8],m[9]))
for k,n in sorted(c.items()): print(n,*k,'e.g.',*ex[k])
