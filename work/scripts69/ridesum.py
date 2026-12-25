import sys,re,glob,statistics as st
S='/tmp/claude-0/s/686048721286/scratchpad/v2/69/rd/'
for a in sys.argv[1:]:
    name,_,pat=a.rpartition('='); rows=[]
    for f in sorted(sum((glob.glob(S+p+'.txt') for p in pat.split(',')),[])):
        for l in open(f):
            m=re.search(r'\] \d+ (\w+) ([\d.]+) s (\d+) m (\d+) parcels pay (\d+) from ([-\d.]+) left ([-\d.]+) jumps (\d+) dashes (\d+) bumps (\d+) speed ([\d.]+)',l)
            if m: rows.append((m[1]=='home',float(m[2]),int(m[3]),int(m[4]),int(m[5]),float(m[7]),int(m[8]),int(m[9]),int(m[10])))
    if not rows: print(name or pat,'nothing'); continue
    n=len(rows); t=sorted(r[1] for r in rows); q=lambda v,x: sorted(v)[int(x*(len(v)-1))]
    print('%-26s %3d rides | home %3.0f %% | seconds %5.1f, half under %5.1f, tenth under %5.1f | %5.0f m | %4.1f parcels | pay %4.0f (half under %4.0f) | jumps %3.0f dashes %.1f bumps %.1f'%(name or pat,n,100*sum(r[0] for r in rows)/n,st.mean(t),q(t,.5),q(t,.1),st.mean(r[2] for r in rows),st.mean(r[3] for r in rows),st.mean(r[4] for r in rows),q([r[4] for r in rows],.5),st.mean(r[6] for r in rows),st.mean(r[7] for r in rows),st.mean(r[8] for r in rows)))
