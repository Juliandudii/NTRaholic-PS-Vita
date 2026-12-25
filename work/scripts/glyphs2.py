import sys,csv,io,json,os,glob
S=sys.argv[1]; csv.field_size_limit(10**8); tot={}
for p in sorted(glob.glob(S+'/textassets/*Table*')):
    raw=open(p,encoding='utf-8-sig',errors='replace').read(); best=None
    for dl in ',\t;':
        rows=list(csv.reader(io.StringIO(raw),delimiter=dl))
        if best is None or len(rows[0])>len(best[0]): best=rows
    h=best[0]; print(os.path.basename(p),'rows',len(best)-1,'columns',h[:12])
    for i,name in enumerate(h):
        if i==0: continue
        col=[r[i] for r in best[1:] if len(r)>i and r[i]]; s=set(''.join(col))
        c=lambda a,b:sum(a<=ord(x)<=b for x in s)
        print(f"   {name[:28]:28s} filled {len(col):5d} chars {sum(map(len,col)):7d} distinct {len(s):5d} CJK {c(0x4e00,0x9fff):5d} kana {c(0x3040,0x30ff):4d} hangul {c(0xac00,0xd7a3):4d} longest {max(map(len,col),default=0)}"); tot.setdefault(name,set()).update(s)
u=set().union(*tot.values()); print('all languages: distinct',len(u),'non-Latin',sum(ord(c)>0x24f for c in u)); json.dump({k:''.join(sorted(v)) for k,v in tot.items()},open(S+'/glyphs.json','w'),ensure_ascii=False)
