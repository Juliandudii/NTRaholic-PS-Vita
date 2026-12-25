# one session that plays every story and replay in its place, one after the other, twice; notes the memory after each
import re,glob
S='/tmp/claude-0/s/686048721286/scratchpad/'; R=[l.split() for l in open(S+'v2/71/real.lst')]; o=['20 load 2','440 mem','450 bot speed 6']; t=460; order={'2':0,'1':1,'7':2,'3':3}; missing=0
for rnd in range(2):
    now='2' if rnd==0 else None
    for sc,k,n in sorted(R,key=lambda r:(order.get(r[0],9),r[1],r[2])):
        try: f=int(re.search(r'finished after .*frame (\d+)',open(S+'v2/70/asst/%s_%s_%s.log'%(k,n,sc),errors='replace').read())[1])
        except Exception: missing+=1; continue
        if sc!=now: o.append('%d scene %s'%(t,sc)); t+=400; now=sc; o.append('%d mem'%(t-5))
        o.append('%d bot %s %s'%(t,k,n)); t+=max(200,f-460)+160; o.append('%d mem'%(t-3))
o.append('%d quit'%(t+20)); open(S+'v2/71/long/all.txt','w').write('\n'.join(o)+'\n'); print(len(R),'stories, twice;',t,'pictures;',missing,'without a length')
