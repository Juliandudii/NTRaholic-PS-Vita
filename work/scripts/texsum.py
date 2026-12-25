import csv,sys
from collections import defaultdict
a=defaultdict(lambda:[0,0,0]); big=[]
for r in csv.DictReader(open(sys.argv[1])):
    f=r["vita_format"]; b=int(r["vita_bytes"]); w,h=int(r["vita_width"]),int(r["vita_height"]); a[f][0]+=1; a[f][1]+=b; a[f][2]+=w*h*4
    if f in("P4","P8","RGBA8","A8"): big.append((w*h*4,f,r["file"],r["path_id"],r["width"],r["height"],r["filter"]))
for k,v in a.items(): print(k,v[0],round(v[1]/1e6,1),"MB; as RGBA8",round(v[2]/1e6,1),"MB")
big.sort(reverse=True); print(*big[:14],sep="\n")
npot=[r for r in csv.DictReader(open(sys.argv[1])) if r["wrap"] not in("clamp",) ]; print("not clamped",len(npot))
from collections import Counter
print(Counter((r["filter"],r["wrap"]) for r in csv.DictReader(open(sys.argv[1]))))
