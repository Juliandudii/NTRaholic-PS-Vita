import sys, os, UnityPy, re
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
env = UnityPy.load(src)
rows=[]
for o in env.objects:
    if o.type.name=="TextAsset":
        d=o.read(); s=d.m_Script
        b=s.encode('utf-8','surrogateescape') if isinstance(s,str) else bytes(s)
        nm=re.sub(r'[^\w\-. ]','_',d.m_Name)
        open(os.path.join(out,f"{o.path_id}_{nm}.txt"),'wb').write(b)
        rows.append((len(b),d.m_Name,b[:60]))
rows.sort(reverse=True)
print(len(rows))
for r in rows: print(r[0], r[1], r[2])
