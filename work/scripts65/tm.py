# tm.py <from tick> <folder> [folder to compare with]: average and slowest pictures of every run on the timing model
import glob,sys,os,re
lo=int(sys.argv[1]); D=sys.argv[2:]
def read(f):
    F={}
    if not os.path.exists(f): return F
    for l in open(f):
        if l[0]=='F': a=l.split('\t'); F[int(a[1])]=int(a[2])/444e3
    return F
def black(f):
    b=set(); on=None
    for l in open(f[:-4]+'.log',errors='replace') if os.path.exists(f[:-4]+'.log') else []:
        m=re.search(r'\[black\] (\d+) (\d)',l)
        if m:
            if m[2]=='1': on=int(m[1])
            elif on is not None: b|=set(range(on,int(m[1])+1)); on=None
        k=re.search(r'\[load\] (\d+)',l)
        if k: b.add(int(k[1])-1)
    return b
for f in sorted(glob.glob(D[0]+'/*.tsv')):
    F=read(f); b=black(f); v=sorted((x,k) for k,x in F.items() if k>=lo and k not in b)
    if not v: continue
    s='%-14s %4d pictures, average %5.2f'%(os.path.basename(f)[:-4],len(v),sum(x for x,_ in v)/len(v))
    if len(D)>1:
        G=read(D[1]+'/'+os.path.basename(f)); w=[x for k,x in G.items() if k>=lo and k not in b]; s+=' (before %5.2f, slowest %5.1f)'%(sum(w)/max(1,len(w)),max(w or [0]))
    print(s,'slowest',' '.join('%d:%.1f'%(k,x) for x,k in v[::-1][:8]))
