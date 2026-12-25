P='/home/user/ntraholic-vita-port/port/art/toys.py'
s=open(P).read()
a=s.index('# ---- the garden: plants'); b=s.index('# ---- the capsule machine'); s=s[:a]+s[b:]
i=s.index('for k, b in PLANTS.items()'); j=s.index('\n',i)+1; s=s[:i]+s[j:]
s=s.replace('JOBS.update(pl_can=(svg(166, 104, CAN), 150, 94), pl_box=(svg(240, 88, BOX), 252, 92), cap_machine','JOBS.update(cap_machine')
i=s.index('for k, (w, h, b) in CAT.items():'); j=s.index('for k, (w, h, b) in CAPSULE.items()'); s=s[:i]+s[j:]
s=s.replace('the garden and the cat on the balcony, ','')
open(P,'w').write(s)
