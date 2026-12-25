# turns friendly lines into the input list of the simulated console: "<tick> tap x y" (game coordinates 1920x1080 from top left), "hold x y n", "press button [n]", "stick l|r x y n" (-1..1)
import sys
B=dict(select=1,start=8,up=0x10,right=0x20,down=0x40,left=0x80,l=0x100,r=0x200,triangle=0x1000,circle=0x2000,cross=0x4000,square=0x8000)
ev=[]
for l in open(sys.argv[1]):
    a=l.split('#')[0].split()
    if len(a)<2: continue
    t=int(a[0]); c=a[1]
    if c in('tap','hold','rtap'):
        n=int(a[4]) if len(a)>4 else 4; x=int(a[2]); y=int(a[3])+4
        if c=='rtap': ev.append((t-2,'b',B['square'],1)); ev.append((t+n+1,'b',B['square'],0))
        ev.append((t,'t',(1,x,y),0)); ev.append((t+n,'t',(0,0,0),0))
    elif c=='press':
        n=int(a[3]) if len(a)>3 else 3
        for k in a[2].split('+'): ev.append((t,'b',B[k],1)); ev.append((t+n,'b',B[k],0))
    elif c=='stick':
        n=int(a[5]); v=tuple(max(0,min(255,int(round(127.5+float(q)*127.5)))) for q in a[3:5]); ev.append((t,a[2],v,0)); ev.append((t+n,a[2],(128,128),0))
ev.sort(key=lambda e:e[0]); b=0; L=R=(128,128); T=(0,0,0); out={}
for t,k,v,on in ev:
    if k=='b': b=b|v if on else b&~v
    elif k=='t': T=v
    elif k=='l': L=v
    else: R=v
    out[t]='%d 0x%x %d %d %d %d %d %d %d'%((t,b)+L+R+T)
if out: print('\n'.join(out[t] for t in sorted(out)))
