import sys,bisect,re
A=[];N=[]
for l in open(sys.argv[2],errors='replace'):
    p=l.rstrip('\n').split(' ',2); A.append(int(p[0],16)); N.append(p[2])
for l in list(open(sys.argv[1],errors='replace')):
    if not l.startswith('[gc] '): continue
    a=[int(x,16)-0x555555554000 for x in re.findall(r'0x([0-9a-f]+)',l)]
    print(re.sub(r' 0x.*','',l.strip())); 
    if a: print('      '+' < '.join(N[bisect.bisect_right(A,x)-1][:60] for x in a[:9]))
