import glob,os,json,collections
from fontTools.ttLib import TTFont
F='/home/user/ntraholic-vita-port/port/fonts/'
cm={n:set(TTFont(F+n).getBestCmap()) for n in ['PortUI-Medium.ttf','PortUI-Bold.ttf','PortSans-Regular.ttf','PortSans-Bold.ttf','PortCJK-JP.otf','PortCJK-SC.otf','PortCJK-TC.otf','PortCJK-KR.otf','PortBrush.ttf']}
for n,c in cm.items(): print(n,len(c))
use=collections.Counter(); where={}
for f in glob.glob('/tmp/claude-0/s/686048721286/scratchpad/textassets/*.txt'):
    t=open(f,encoding='utf-8-sig',errors='replace').read()
    if 'inkVersion' not in t[:400]: continue
    try: j=json.loads(t)
    except Exception as e: continue
    def w(x):
        if isinstance(x,str):
            if x.startswith('^'):
                for c in x[1:]:
                    use[c]+=1; where.setdefault(c,set()).add(os.path.basename(f))
        elif isinstance(x,list):
            for y in x: w(y)
        elif isinstance(x,dict):
            for y in x.values(): w(y)
    w(j)
import csv
for r in csv.reader(open('/home/user/ntraholic-vita-port/port/tailor/texts.tsv',encoding='utf-8'),delimiter='\t'):
    for cell in r[1:2]:
        for c in cell: use[c]+=1; where.setdefault(c,set()).add('texts.tsv')
miss=collections.defaultdict(list)
for c,n in use.items():
    o=ord(c)
    if o in cm['PortUI-Medium.ttf']: continue
    k=next((n2 for n2 in ['PortSans-Regular.ttf','PortCJK-JP.otf','PortCJK-SC.otf','PortCJK-TC.otf','PortCJK-KR.otf'] if o in cm[n2]),'NONE'); miss[k].append((n,c))
for k,v in miss.items(): v.sort(reverse=True); print(k,len(v),' '.join('U+%04X(%d,%s)'%(ord(c),n,sorted(where[c])[0][:24]) for n,c in v[:30]))
print('--- English files only')
eng=collections.Counter(); w2={}
for f in glob.glob('/tmp/claude-0/s/686048721286/scratchpad/textassets/*.txt'):
    t=open(f,encoding='utf-8-sig',errors='replace').read()
    if 'inkVersion' not in t[:400]: continue
    j=json.loads(t); s=[]
    def w(x):
        if isinstance(x,str):
            if x.startswith('^'): s.append(x[1:])
        elif isinstance(x,list):
            for y in x: w(y)
        elif isinstance(x,dict):
            for y in x.values(): w(y)
    w(j); s=''.join(s); cj=sum(0x3040<=ord(c)<0xa000 or 0xac00<=ord(c)<0xd7b0 for c in s)
    if cj>len(s)*.05: continue
    for c in s:
        if ord(c) not in cm['PortUI-Medium.ttf']: eng[c]+=1; w2.setdefault(c,set()).add(os.path.basename(f))
for c,n in eng.most_common(60): print('U+%04X %d in %d files, sans %s jp %s'%(ord(c),n,len(w2[c]),ord(c) in cm['PortSans-Regular.ttf'],ord(c) in cm['PortCJK-JP.otf']),sorted(w2[c])[:2])
