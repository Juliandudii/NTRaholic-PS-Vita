import glob,json,collections,os
from fontTools.ttLib import TTFont
F='/home/user/ntraholic-vita-port/port/fonts/'; cm={n:set(TTFont(F+n).getBestCmap()) for n in ['PortUI-Medium.ttf','PortSans-Regular.ttf','PortCJK-JP.otf']}
def strings(x,o):
    if isinstance(x,str):
        if x[:1]=='^': o.append(x[1:])
    elif isinstance(x,list):
        for y in x: strings(y,o)
    elif isinstance(x,dict):
        for y in x.values(): strings(y,o)
c=collections.Counter(); w=collections.defaultdict(set); n=0
for f in glob.glob('/tmp/claude-0/s/686048721286/scratchpad/textassets/*.txt'):
    t=open(f,encoding='utf-8-sig',errors='replace').read()
    if 'inkVersion' not in t[:400]: continue
    o=[]; strings(json.loads(t),o); s=''.join(o); cj=sum(0x3040<=ord(q)<0xfb00 for q in s)
    if cj>20: continue
    n+=1
    for q in s:
        if ord(q)>126: c[q]+=1; w[q].add(os.path.basename(f))
print(n,'English files')
for q,k in c.most_common(): print('U+%04X x%d in %d files; menu font %s, game font %s, jp %s'%(ord(q),k,len(w[q]),*[ord(q) in cm[z] for z in cm]),sorted(w[q])[:2])
