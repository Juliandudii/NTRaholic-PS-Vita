# four long sessions for the simulated console: the stories of one place each, and a mixed one that changes the place all the time
import re
S='/tmp/claude-0/s/686048721286/scratchpad/'; R=[l.split() for l in open(S+'v2/71/real.lst')]
def ln(r): return max(200,int(re.search(r'finished after .*frame (\d+)',open(S+'v2/70/asst/%s_%s_%s.log'%(r[1],r[2],r[0]),errors='replace').read())[1])-460)+160
def session(name,rows):
    o=['20 load 2','450 bot speed 6']; t=460; now='2'
    for r in rows:
        if r[0]!=now: o.append('%d scene %s'%(t,r[0])); t+=400; now=r[0]
        o.append('%d bot %s %s'%(t,r[1],r[2])); t+=ln(r)
    o.append('%d quit'%(t+20)); open(S+'v2/71/long/%s.txt'%name,'w').write('\n'.join(o)+'\n'); print(name,len(rows),'stories',t,'ticks')
by={c:sorted(r for r in R if r[0]==c) for c in '2173'}
for c in '217': session('only'+c,by[c])
mix=[]; q={c:list(by[c]) for c in '2173'}
while len(mix)<44 and any(q.values()):
    for c in '2173':
        if q[c]: mix.append(q[c].pop(len(q[c])//2))
session('mix',mix)
