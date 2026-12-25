import csv,glob,collections
from fontTools.ttLib import TTFont
csv.field_size_limit(1<<30)
F='/home/user/ntraholic-vita-port/port/fonts/'; cm={n:set(TTFont(F+n).getBestCmap()) for n in ['PortUI-Medium.ttf','PortSans-Regular.ttf','PortCJK-JP.otf']}
f=glob.glob('/tmp/claude-0/s/686048721286/scratchpad/textassets/*InkTable*')[0]
rows=list(csv.reader(open(f,encoding='utf-8-sig',newline=''))); h=rows[0]; e=h.index('English'); print(h[:8],len(rows))
c=collections.Counter(); w=collections.defaultdict(list)
for r in rows[1:]:
    if len(r)<=e: continue
    for q in r[e]:
        if ord(q)>126 or ord(q)<32: c[q]+=1; w[q].append(r[0])
for q,k in c.most_common(): print('U+%04X x%d; menu font %s, game font %s, jp %s'%(ord(q),k,*[ord(q) in cm[z] for z in cm]),w[q][:2])
