# ed.py <file relative to port/> < pairs: blocks "<<<<\nold\n====\nnew\n>>>>"; each old text must occur exactly once
import sys,re
P='/home/user/ntraholic-vita-port/port/'; p=P+sys.argv[1]; s=open(p,encoding='utf-8').read(); t=sys.stdin.read(); n=0
for m in re.finditer(r'<<<<\n(.*?)\n====\n(.*?)\n?>>>>',t,re.S):
    a,b=m.group(1),m.group(2); k=s.count(a)
    if k!=1: sys.exit('%s: block %d occurs %d times: %s' % (sys.argv[1],n+1,k,a[:160]))
    s=s.replace(a,b); n+=1
if not n: sys.exit('no blocks')
open(p,'w',encoding='utf-8').write(s); print(sys.argv[1],n,'changes')
