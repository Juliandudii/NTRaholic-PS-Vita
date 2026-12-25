# firstlist.py: converter/first.tsv: the pictures the recorded runs showed, in the order in which most of them turn up
import glob,struct,collections,zlib,os,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'
d=open(sys.argv[1],'rb'); m,v,n,s=struct.unpack('<4sIII',d.read(16)); E=[struct.unpack('<qIHHHHHHHHBBBBIIQ',d.read(48)) for _ in range(n)]
G=open(S+'G.txt').read().strip(); names={zlib.crc32(f.lower().encode()):f for r,_,fs in os.walk(G) for f in fs}; names[zlib.crc32(b'walker')]='walker'
runs=collections.Counter(); pos=collections.defaultdict(list)
for f in glob.glob(sys.argv[2]+'/*.ord'):
    done=set()
    for l in open(f):
        if l[0]=='p': continue
        i=int(l.split()[0])
        if i<n and i not in done: done.add(i); runs[i]+=1; pos[i].append(len(done))
o=sorted(runs,key=lambda i:(-(runs[i]>=5),E[i][14]>50000 and runs[i]<5,sorted(pos[i])[len(pos[i])//2]))
with open('/home/user/ntraholic-vita-port/converter/first.tsv','w') as f:
    f.write('# Pictures that test runs of the whole game showed (data file, number, size: 0 the largest), the most important first: textures.pack begins with them. Made from the lists that the test program writes with ORDER=<file>.\n')
    for i in o: f.write('%s\t%d\t%d\n'%(names[E[i][1]],E[i][0],E[i][13]&15))
print(len(o),'pictures, %.1f MB packed'%(sum(E[i][14] for i in o)/1e6))
