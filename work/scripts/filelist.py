import os,sys
d=sys.argv[1]; L=[l.split() for l in open(d+'/files.txt')]
with open(d+'/files.txt','w',newline='\n') as f:
    for _,n in L: f.write(f"{os.path.getsize(os.path.join(d,n))} {n}\n")
