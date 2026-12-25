S='/tmp/claude-0/s/686048721286/scratchpad/'
import sys
src=open(S+'scripts/densum4.py').read(); src=src.split("if __name__")[0]; exec(src)
print(len(d),'pictures'); r=[]; lo,hi,mn=map(float,sys.argv[1:4])
for k,e in d.items():
    if e['big']>mn: r.append((e['avg'],k,e))
r.sort(key=lambda x:x[0])
for a,k,e in r:
    if a<lo or a>hi: t=names.get(k,{}); print('%.2f (%.2f-%.2f)'%(a,e['lo'],e['hi']),'area',int(e['big']),'orig',e['w'],e['h'],'stored',e['vw'],e['vh'],t.get('name','?')[:36],k[1],dict(e['sc'].most_common(1)))
