import sys,struct,os
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert as c
S='/tmp/claude-0/s/686048721286/scratchpad/'; G=open(S+'G.txt').read().strip(); A={}
for l in open(sys.argv[1]):
    f,p=l.rsplit(' ',1); p=int(p); a=A.get(f) or A.setdefault(f,c.Asset(os.path.join(G,f))); b=a.read(p); n,=struct.unpack_from('<I',b,0); print(f.split('.')[0][-9:],p,a.objects[p][0],b[4:4+n].decode('utf8','replace')[:40])
