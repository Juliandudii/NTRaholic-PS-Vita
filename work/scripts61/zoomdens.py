# how many stored pixels lie under one of the screen, by zoom; arguments: tsv files of "densto"
import sys,collections
for f in sys.argv[1:]:
    rows=[l.rstrip('\n').split('\t') for l in open(f)]; c=collections.Counter(); area=collections.Counter(); hi=[]; lo=[]
    for r in rows:
        big=float(r[9]); avg=float(r[10]); k='<.7' if avg<.7 else '<.95' if avg<.95 else '<1' if avg<.995 else '<1.3' if avg<1.3 else '<1.52' if avg<1.52 else '<1.8' if avg<1.8 else '>1.8'
        c[k]+=1; area[k]+=big
        if avg>1.52: hi.append((round(avg,2),int(big),r[1],r[2]+'x'+r[3]))
        if avg<.95: lo.append((int(big),round(avg,2),r[1],r[2]+'x'+r[3]))
    t=sum(area.values()); print(f.split('/')[-1],len(rows),{k:(c[k],'%.0f%%'%(100*area[k]/t)) for k in ('<.7','<.95','<1','<1.3','<1.52','<1.8','>1.8') if c[k]}); print('   too fine:',sorted(hi)[::-1][:8]); print('   soft:',sorted(lo)[::-1][:8])
