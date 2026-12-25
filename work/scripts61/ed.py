# ed.py: helper for exact replacements; every old text must occur exactly once
import sys
P='/home/user/ntraholic-vita-port/port/engine/'
class F:
    def __init__(s,n): s.n=n if n[0]=='/' else P+n; s.t=open(s.n,encoding='utf-8').read(); s.o=s.t
    def r(s,a,b,c=1):
        k=s.t.count(a)
        if k!=c: print('!!',s.n.split('/')[-1],'found',k,'times:',a[:110]); sys.exit(1)
        s.t=s.t.replace(a,b); return s
    def w(s): open(s.n,'w',encoding='utf-8').write(s.t); print(s.n.split('/')[-1],len(s.o),'->',len(s.t))
