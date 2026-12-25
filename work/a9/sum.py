# sum.py <result> [lines]: time of a frame at 444 MHz, and the functions that cost most (own time, or with everything they call)
import sys
F=[]; P=[]
for l in open(sys.argv[1]):
    c=l.rstrip('\n').split('\t')
    if l[0]=='F': F.append([float(x) for x in c[1:]])
    elif l[0] in 'PS': P.append([c[0]]+[float(x) for x in c[1:8]]+[c[8]])
ms=444e3; cy=sorted(f[1] for f in F); n=len(cy); avg=sum(cy)/n; q=lambda p: cy[min(n-1,int(p*n))]
print('%s: %d frames, average %.2f ms, half %.2f, 95 of 100 %.2f, slowest %.2f ms | instructions %.2f M, IPC %.2f, L1 misses %d, L2 misses %d, wrong branches %d, writes to graphics memory %d, reads %d'%(sys.argv[1].split('/')[-1][:-4],n,avg/ms,q(.5)/ms,q(.95)/ms,cy[-1]/ms,sum(f[2] for f in F)/n/1e6,sum(f[2] for f in F)/sum(cy),sum(f[4] for f in F)/n,sum(f[5] for f in F)/n,sum(f[6] for f in F)/n,sum(f[8] for f in F)/n,sum(f[9] for f in F)/n))
L=int(sys.argv[2]) if len(sys.argv)>2 else 0
if L:
    print(' with everything they call (us a frame):'); 
    for p in sorted(P,key=lambda p:-p[2])[:L]: print('  %8.1f us  %8.2f calls  %s'%(p[2]/444,p[1],p[8][:110]))
    print(' own time:')
    for p in sorted(P,key=lambda p:-p[3])[:L]: print('  %8.1f us  %8.2f calls  %7d instr  L1 %6.1f L2 %6.1f  %s'%(p[3]/444,p[1],p[4],p[5],p[6],p[8][:100]))
    print(' system calls a frame:')
    for p in sorted([p for p in P if p[0]=='S'],key=lambda p:-p[1])[:L//2]: print('  %8.2f  %s'%(p[1],p[8][:80]))
