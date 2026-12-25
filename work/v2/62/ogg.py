import sys, struct
a,b=(open(f,'rb').read() for f in sys.argv[1:3]); print('sizes',len(a),len(b)); m,v,n,start=struct.unpack_from('<4sIII',a,0)
same=other=pages=0; head=a[:start]==b[:start]
for i in range(n):
    e=struct.unpack_from('<qIIIIIIQ',a,16+40*i); f=struct.unpack_from('<qIIIIIIQ',b,16+40*i); assert e==f
    x=bytearray(a[e[7]:e[7]+e[5]]); y=bytearray(b[e[7]:e[7]+e[5]]); p=0; assert x[:4]==b'OggS'
    while p<len(x):
        assert x[p:p+4]==b'OggS'==y[p:p+4]; k=x[p+26]; size=27+k+sum(x[p+27:p+27+k]); x[p+14:p+18]=y[p+14:p+18]=b'....'; x[p+22:p+26]=y[p+22:p+26]=b'....'; p+=size; pages+=1
    if x==y: same+=1
    else: other+=1
print('table equal',head,'| sounds',n,'pages',pages,'| equal apart from the stream number and its checksum',same,'| really different',other)
