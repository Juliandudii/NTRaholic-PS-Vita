# cells.py <regular expression of keys> [table]: the English cells as they appear with the port's changes; explicit ones are only counted
import csv,re,sys
S='/tmp/claude-0/s/686048721286/scratchpad'; T=sys.argv[2] if len(sys.argv)>2 else 'UITable'; F={'UITable':'3489_UITable.txt','ScriptTable':'3459_ScriptTable.txt'}[T]
ch=[l.rstrip('\n').split('\t') for l in open('/home/user/ntraholic-vita-port/port/tailor/texts.tsv',encoding='utf-8') if l.strip() and l[0]!='#']
bad=re.compile(r'sex|cum\b|cumm|orgas|pleasur|climax|nake|nude|breast|boob|puss|vagin|cock|dick|penis|condom|sperm|ejac|womb|anal|butt\b|panti|underw|bra\b|strip|fuck|slut|whore|bitch|horny|arous|erotic|porn|masturb|lick|suck|thrust|creampie|pregnan|insert|nipple|hentai|lewd|moan|cuck|semen|penetr|lust|foreplay|virgin|naughty|seduc|orgy',re.I)
rows=list(csv.reader(open(S+'/textassets/'+F,encoding='utf-8-sig',newline=''))); en=rows[0].index('English'); hid=0
for r in rows[1:]:
    if len(r)<=en or not re.search(sys.argv[1],r[0]) or not r[en].strip(): continue
    t=r[en]
    for c in ch:
        if c[0]==T and c[1]==r[0] and c[2] in ('0','en','English'): t=c[4] if c[3]=='*' else t.replace(c[3],c[4])
    t=t.replace('\r','').replace('\n','~')
    if bad.search(t) or bad.search(r[0]): hid+=1; continue
    print(r[0],'|',t[:330])
print('hidden',hid)
