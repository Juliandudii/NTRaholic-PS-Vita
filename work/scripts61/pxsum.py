"""pxsum.py <folder>…: the graphics chip's work in all runs of the folders, by kind; heaviest pictures"""
import sys,glob,os; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61')
from evid import chip, cols
real={tuple(l.split()) for l in open('/tmp/claude-0/s/686048721286/scratchpad/v2/60/reg_real.lst') if l.strip()}
groups={}; top=[]
for d in sys.argv[1:]:
    for f in glob.glob(d+'/*.px'):
        n=os.path.basename(f)[:-3]; r=[(v[0],)+tuple(chip(v[1:20])) for v in map(cols,open(f)) if v]
        if not r: print('empty',n); continue
        k=n.split('_')[0]
        if k in('story','replay'):
            sc=n.rsplit('_',1); kinds=['all stories']; 
            if (sc[1],k,sc[0][len(k)+1:]) in real: kinds.append('stories (real places)')
        else: kinds=[{'chat':'chats','t':'test runs'}[k]]
        for g in kinds: groups.setdefault(g,[]).append((n,r))
        m=max(r,key=lambda x:x[2]); top.append((m[2],m[1],m[0],n))
for g,q in groups.items():
    P=sum(len(r) for n,r in q); a=[x[2] for n,r in q for x in r]; o=[x[1] for n,r in q for x in r]; a.sort()
    print('%-22s %4d runs %7d pictures  own count %.2f, with the price %.2f; over 16.67: %d, over 15: %d, over 14: %d; heaviest %.2f; 99.9 %% below %.2f'%(g,len(q),P,sum(o)/P,sum(a)/P,sum(x>16.667 for x in a),sum(x>15 for x in a),sum(x>14 for x in a),a[-1],a[int(len(a)*.999)]))
top.sort(reverse=True); print('; '.join('%s %.2f at %s'%(n,p,t) for p,o,t,n in top[:14]))
