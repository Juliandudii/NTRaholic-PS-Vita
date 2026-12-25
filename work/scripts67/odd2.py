# code points outside of the usual fonts in the compiled stories, with the number of affected lines per story (no texts)
import glob, os, re, sys, collections
from fontTools.ttLib import TTFont
P='/home/user/ntraholic-vita-port/port/fonts/'; u=None
for n in ('PortSans-Regular.ttf','PortSans-Bold.ttf'):
    c=set(TTFont(P+n).getBestCmap()); u=c if u is None else u&c
tot=collections.Counter()
for f in sorted(glob.glob(sys.argv[1]+'/*')):
    try: t=open(f,encoding='utf-8-sig').read()
    except Exception: continue
    if '"inkVersion"' not in t[:200]: continue
    n=0; ch=collections.Counter(); lines=0
    for p in re.findall(r'"\^((?:[^"\\]|\\.)*)"',t):
        p=p.encode().decode('unicode_escape').encode('latin-1','ignore').decode('utf-8','ignore') if '\\u' in p else p
        lines+=1; o=[c for c in p if ord(c)>126 and ord(c) not in u]
        if o: n+=1; ch.update(o)
    if n: print('%-52s lines %4d, with such letters %4d: %s'%(os.path.basename(f)[:52],lines,n,' '.join('U+%04X x%d'%(ord(c),k) for c,k in ch.most_common(5)))); tot.update(ch)
print(len(tot),'different')
