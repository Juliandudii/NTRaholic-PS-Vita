# English texts of the notices and the interface, without anything explicit: such rows are only counted
import csv,sys,re,io
S='/tmp/claude-0/s/686048721286/scratchpad'; f=sys.argv[1]; want=sys.argv[2] if len(sys.argv)>2 else ''
bad=re.compile(r'sex|cum|orgas|pleasur|climax|nake|nude|breast|boob|puss|vagin|cock|dick|penis|condom|sperm|ejac|womb|anal|butt|panti|underw|bra\b|strip|fuck|slut|whore|bitch|horny|arous|erotic|porn|masturb|lick|suck|thrust|creampie|pregnan|insert|nipple|hentai|lewd|moan|h-|cuck|ntr|semen|penetr|lust|devil|submissi|exposure|seduc|hypno|rape|drunk|harass|touch her|her body',re.I)
t=open(f,encoding='utf-8-sig').read(); rows=list(csv.reader(io.StringIO(t))); head=rows[0]; print(head[:8]); en=[i for i,h in enumerate(head) if 'nglish' in h or h.strip().lower()=='en']; en=en[0] if en else 1; hid=0
for r in rows[1:]:
    if len(r)<=en or not r[en].strip(): continue
    if want and not re.search(want,r[0]): continue
    if bad.search(r[en]) or bad.search(r[0]): hid+=1; continue
    print(r[0]+' | '+r[en].replace('\n',' / ')[:260])
print('hidden',hid)
