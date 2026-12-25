# average and slowest time of stretches of one timing run: where.py <tsv> name:from:to...
import sys
F={}
for l in open(sys.argv[1]):
    if l[0]=='F': a=l.split('\t'); F[int(a[1])]=int(a[2])/444e3
for w in sys.argv[2:]:
    n,a,b=w.split(':'); v=[(F[t],t) for t in range(int(a),int(b)) if t in F]
    if v: print(f'{n:10} average {sum(x for x,_ in v)/len(v):5.2f}  slowest {max(v)[0]:5.2f} at {max(v)[1]}',end=' | ')
print()
