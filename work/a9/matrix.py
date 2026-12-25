# matrix.py <lines> <results...>: own time (us a frame) of the most expensive functions, one column per place
import sys
n=int(sys.argv[1]); T={}; names=[]; av=[]
for f in sys.argv[2:]:
    nm=f.split('/')[-1][:-4]; names.append(nm); c=[]
    for l in open(f):
        p=l.rstrip('\n').split('\t')
        if l[0]=='F': c.append(float(p[2])/444)
        elif l[0]=='P': T.setdefault(p[8],{})[nm]=float(p[3])/444
    av.append((sum(c)/len(c),max(c)))
print(' '*46+''.join('%8s'%x[:7] for x in names)); print('%-46s'%'average (us)'+''.join('%8.0f'%a[0] for a in av)); print('%-46s'%'slowest (us)'+''.join('%8.0f'%a[1] for a in av))
for k in sorted(T,key=lambda k:-sum(T[k].values()))[:n]: print('%-46s'%k[:45]+''.join('%8.0f'%T[k][x] if x in T[k] and T[k][x]>=.5 else '       .' for x in names))
