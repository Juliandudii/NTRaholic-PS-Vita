# the simulated console's input lines (tap, press, stick) as the PC build's finger, pad and stick commands
import sys
N=dict(cross='ok',circle='back',square='square',triangle='triangle',l='l',r='r',up='up',down='down',left='left',right='right',start='start',select='select'); out=[(1,'pad -ok')] # from the first frame on the console's kind of input, without a mouse
for l in open(sys.argv[1]):
    a=l.split('#')[0].split()
    if len(a)<2: continue
    t=int(a[0]); c=a[1]
    if c in('tap','hold','rtap'):
        n=int(a[4]) if len(a)>4 else 4
        if c=='rtap': out+=[(t-2,'pad +square'),(t+n+1,'pad -square')]
        out+=[(t,'finger 1 %s %s'%(a[2],a[3])),(t+n,'finger 1 up')]
    elif c=='press':
        n=int(a[3]) if len(a)>3 else 3
        for k in a[2].split('+'): out+=[(t,'pad +'+N[k]),(t+n,'pad -'+N[k])]
    elif c=='stick': out+=[(t,'stick %s %s %g'%(a[2],a[3],-float(a[4]))),(t+int(a[5]),'stick %s 0 0'%a[2])]
    else: out.append((t,' '.join(a[1:])))
out.sort(key=lambda e:e[0]); print('\n'.join('%d %s'%e for e in out))
