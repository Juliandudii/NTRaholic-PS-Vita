import sys,struct,os,zlib
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert as c
S='/tmp/claude-0/s/686048721286/scratchpad/'; G=open(S+'G.txt').read().strip(); A={}
names={zlib.crc32(f.lower().encode()):os.path.join(r,f) for r,_,fs in os.walk(G) for f in fs}
d=open(S+'vdata/textures.pack','rb'); m,v,n,s=struct.unpack('<4sIII',d.read(16)); E=[struct.unpack('<qIHHHHHHHHBBBBIIQ',d.read(48)) for _ in range(n)]
def name(i):
    e=E[i]; f=names.get(e[1]); 
    if not f: return '?'
    a=A.get(f) or A.setdefault(f,c.Asset(f)); b=a.read(e[0]); k,=struct.unpack_from('<I',b,0); return b[4:4+k].decode('utf8','replace')[:24]
for l in open(sys.argv[1]):
    if l[0]=='p': print('\n##',l.strip()); continue
    i,f=map(int,l.split()); 
    if f>=int(sys.argv[2]): print('%d:%s(%dK)'%(f,name(i) if i<n else 'port',E[i][14]//1000 if i<n else 0),end=' ')
print()
