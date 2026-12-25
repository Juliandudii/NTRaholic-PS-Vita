# <out name> <stories of each place> <offset>: the same stories three times, marks after the first and the third round
import re,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'; R=[l.split() for l in open(S+'v2/71/real.lst')]
def ln(r): return max(200,int(re.search(r'finished after .*frame (\d+)',open(S+'v2/70/asst/%s_%s_%s.log'%(r[1],r[2],r[0]),errors='replace').read())[1])-460)+160
n,k,off=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); q=['20 load 2','450 speed 6']; t=460; now='2'; L=[]
for c in '2173': L+=sorted((r for r in R if r[0]==c),key=ln)[off:off+k]
for rnd in range(3):
    for r in L:
        if r[0]!=now: q.append('%d scene %s'%(t,r[0])); t+=300; now=r[0]
        q.append('%d %s %s'%(t,r[1],r[2])); t+=ln(r)
    q.append('%d scene 2'%t); t+=300; now='2'
    if rnd!=1: q.append('%d mem %d'%(t-4,1 if rnd==0 else 2))
open(S+'v2/71/leak/%s.bot'%n,'w').write('%d\n%s\n'%(t+5,';'.join(q))); print(n,len(L),'stories',t,'ticks')
