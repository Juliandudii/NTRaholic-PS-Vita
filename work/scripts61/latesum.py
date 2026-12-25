# latesum.py <folder> [n]: visible pictures of the screen that would have had to wait for a picture on the console; the start and direct jumps of the test are left out
import sys,glob,re,collections
d=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 12; rows=[]; tot=0; frames=0
for f in sorted(glob.glob(d+'/*.log')):
    name=f.split('/')[-1][:-4]; t=open(f,errors='replace').read(); m=re.search(r'(\d+) frames in',t); frames+=int(m[1]) if m else 0
    for m in re.finditer(r'\[late\] frame (\d+): (\d+) pictures, ([\d.]+) ms:(.*)',t):
        fr=int(m[1])
        if fr<462: continue
        rows.append((float(m[3]),name,fr,int(m[2]),m[4]))
b=collections.Counter()
for r in rows: b['<2' if r[0]<2 else '<5' if r[0]<5 else '<10' if r[0]<10 else '<30' if r[0]<30 else '<100' if r[0]<100 else '>=100']+=1
print(len(glob.glob(d+'/*.log')),'runs,',frames,'pictures of the screen; with late ones:',len(rows),dict(b))
for r in sorted(rows,reverse=True)[:n]: print('%7.1f ms %s frame %d: %d%s'%(r[0],r[1],r[2],r[3],r[4][:120]))
