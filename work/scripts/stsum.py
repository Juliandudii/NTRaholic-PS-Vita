# sums up the story runs of all scenes; prints the stories that never ran clean
import sys,os,re
S=sys.argv[1]; names=open(S+'/stories.txt').read().split(); scenes=sorted(d for d in os.listdir(S+'/st')); clean={}; other=[]; bad=[]; crash=[]
known=('ryoukan_manager.OnEnable: System.NullReferenceException: the object has been destroyed','lilith_panel.OnEnable','time_pointer.Update')   # the PC version has these too
if len(sys.argv)>2: open(sys.argv[2],'w')
for n in names:
    ok=[]; why={}
    for s in scenes:
        p='%s/st/%s/%s.log'%(S,s,n)
        if not os.path.exists(p): continue
        t=open(p,errors='replace').read()
        ex=set(x for x in re.findall(r'^\[exception\] (.*)',t,re.M) if not x.startswith(known)); fin='finished after' in t or bool(re.search(r'not continueable\n\[error\] 0\n(?!.*not continueable)',t,re.S))
        if 'exit code' in t: crash.append((n,s))
        if fin and not ex and 'exit code' not in t: ok.append(s)
        else: why[s]=('' if fin else 'unfinished ')+' | '.join(sorted(x[:90] for x in ex))
    if ok: clean[n]=ok
    elif why and all('EXTERNAL function' in w or 'function binding' in w for w in why.values()): other.append(n)
    elif why: bad.append((n,why))
if len(sys.argv)>2: open(sys.argv[2],'w').write('\n'.join(n for n in names if n not in other)+'\n')
print('clean somewhere:',len(clean),' other player:',len(other),' never clean:',len(bad),' crashes:',crash)
for n,w in bad: print(n); [print('   ',s,x[:200]) for s,x in sorted(w.items())]
