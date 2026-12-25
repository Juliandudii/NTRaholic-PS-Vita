import json,glob,sys
from collections import Counter
c=Counter()
for f in glob.glob(sys.argv[1]+"/*.json"):
    for t,m,mode,a,st,n in json.load(open(f))["calls"]: c[(mode,st)]+=n
    for t,m,mode,a,st,n in json.load(open(f))["calls"]:
        if mode not in (1,6): print(f.split('/')[-1],t,m,mode,a,n)
print(c)
