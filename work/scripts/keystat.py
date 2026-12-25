import sys,glob,collections
K=set()
for f in glob.glob('/tmp/claude-0/s/686048721286/scratchpad/v2/60/keys*/*'):
    if f.endswith('.log'): continue
    for l in open(f):
        l=l.strip()
        if len(l)==16: K.add(int(l,16))
C=collections.defaultdict(set)
for k in K: C[(k>>60,(k>>32&0xffffff)/8,k>>58&3)].add((k&0xffffffff,k>>56&3))
print(len(K),'keys',len(C),'kinds')
for (f,px,fat),v in sorted(C.items()):
    ch=sorted({c for c,p in v}); print('%s %6.3f fat %d: %3d letters %3d keys  %s'%(['text','bold','brush','icon'][f] if f<4 else f,px,fat,len(ch),len(v),''.join(chr(c) if c<0xe000 else '#' for c in ch)[:90]))
