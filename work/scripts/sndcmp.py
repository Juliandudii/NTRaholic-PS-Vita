import struct,sys
def load(p):
    f=open(p,'rb'); _,_,n,start=struct.unpack('<4sIII',f.read(16)); R=struct.calcsize('<qIIIIIIQ'); t=[struct.unpack('<qIIIIIIQ',f.read(R)) for _ in range(n)]; return f,t
def pages(b):
    out=[]; i=0
    while i<len(b):
        assert b[i:i+4]==b'OggS'; k=b[i+26]; n=27+k+sum(b[i+27:i+27+k]); p=b[i:i+n]; out.append(p[:14]+p[18:22]+p[26:]); i+=n   # without serial number and checksum
    return out
a,b=load(sys.argv[1]),load(sys.argv[2]); same=near=bad=0
for x,y in zip(a[1],b[1]):
    if x[:6]!=y[:6]: bad+=1; continue
    a[0].seek(x[7]); b[0].seek(y[7]); p,q=a[0].read(x[5]),b[0].read(y[5])
    if p==q: same+=1
    elif pages(p)==pages(q): near+=1
    else: bad+=1
print('sounds: identical',same,'other serial number only',near,'different',bad)
