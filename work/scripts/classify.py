"""classify.py <dir of alltimes> [suffix]: every slow picture of all runs: while the picture was black, at a change of scene, or visible"""
import sys,glob,re,os
d=sys.argv[1]; tot=0; slow=0; kinds={'black':0,'scene':0,'visible':0}; vis=[]; avg=0; fine=0; hist={}
for t in sorted(glob.glob(d+'/*.tsv')):
    n=os.path.basename(t)[:-4]; log=open(d+'/'+n+'.log',errors='replace').read(); black=[]; on=None
    for m in re.finditer(r'\[black\] (\d+) (\d)',log):
        if m[2]=='1': on=int(m[1])
        elif on is not None: black.append((on,int(m[1]))); on=None
    if on is not None: black.append((on,10**9))
    rows=[l.split('\t') for l in open(t) if l.startswith('F\t')]
    for r in rows:
        tick=int(r[1]); ms=int(r[2])/444000; tot+=1; avg+=ms
        k=0
        if ms<=16.67: fine+=1; continue
        if any(a-1<=tick<=b+1 for a,b in black): k='black'
        elif ms>200: k='scene'
        else: k='visible'; vis.append((ms,n,tick))
        kinds[k]+=1
print('%d pictures, average %.2f ms, in time %d (%.4f %%), late: %s'%(tot,avg/tot,fine,100*fine/tot,kinds))
for ms,n,tick in sorted(vis,reverse=True): print('  %.1f ms %s %d'%(ms,n,tick))
