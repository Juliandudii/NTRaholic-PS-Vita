from PIL import Image, ImageChops
import sys
D=open(sys.argv[1]).read().split(); T=[int(l.split()[0]) for l in open(sys.argv[2]) if ' shot ' in l]
h=[[l.split() for l in open(d+'/h')] for d in D]; best=max(range(len(D)),key=lambda i:sum(h[i]==x for x in h)); print('most usual run',best,sum(h[best]==x for x in h),'of',len(D))
for i in range(len(D)):
    d=[int(x[0]) for x,y in zip(h[best],h[i]) if x!=y]
    if not d: continue
    print(i,len(d),d[:3],d[-3:],D[i][-6:])
    for n in T:
        a,b=[Image.open(q+'/s%d.png'%n).convert('RGB') for q in (D[best],D[i])]; c=ImageChops.difference(a,b)
        if c.getbbox(): print('  ',n,c.getbbox(),max(m for _,m in c.getextrema()))
