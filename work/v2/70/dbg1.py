import struct,sys,os,zlib
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert
S='/tmp/claude-0/s/686048721286/scratchpad'; f=open(S+'/vnew/textures.pack','rb'); head=f.read(16); n=struct.unpack('<3I',head[4:])[1]; tab=f.read(48*n)
want={3258,2458}; t=convert.sizes()
for p in want: print('table',p,t.get((2,p)))
nums={q[1] for p in want for q in (t.get((2,p)) or [])}|want; print(convert.FILES[2], convert.FILES)
for i in range(n):
    r=struct.unpack('<qI8H4BIIQ',tab[i*48:i*48+48])
    if r[0] in nums: print(r[:14], [q for q in convert.FILES if zlib.crc32(q.lower().encode())==r[1]])
