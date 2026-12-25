# keepwhat.py <textures.pack> <order.bin> <port.pack> [MB kept]: which packed pictures lie in the part that stays in main memory, and what the beginnings of the stories would need
import struct,sys
def table(p):
    f=open(p,'rb'); _,_,n,_=struct.unpack('<4sIII',f.read(16)); return [struct.unpack('<qIHHHHHHHHBBBBIIQ',f.read(48)) for _ in range(n)]
T=table(sys.argv[1]); own=table(sys.argv[3]); keep=float(sys.argv[4])*1048576 if len(sys.argv)>4 else 95*1048576
b=open(sys.argv[2],'rb').read(); _,_,ng,_,np,ne,nt=struct.unpack('<4sIIIIII',b[:28]); P=[struct.unpack('<IIIII',b[28+20*i:48+20*i]) for i in range(np)]
seq=struct.unpack('<%dH'%ne,b[28+20*np:28+20*np+2*ne]); marks=struct.unpack('<%dI'%nt,b[28+20*np+2*ne:])
start=min(e[16] for e in T); inside={i for i,e in enumerate(T) if e[16]+e[14]<=keep}
print('port pictures: %d, %.2f MB raw, %.2f MB packed'%(len(own),sum(e[15] for e in own)/1e6,sum(e[14] for e in own)/1e6))
print('kept: %d of %d pictures, %.1f MB packed'%(len(inside),len(T),sum(T[i][14] for i in inside)/1e6))
listed=set(seq); print('in lists: %d pictures, %.1f MB packed, of these kept %.1f MB'%(len(listed),sum(T[i][14] for i in listed)/1e6,sum(T[i][14] for i in listed&inside)/1e6))
print('kept, but in no list: %d, %.1f MB'%(len(inside-listed),sum(T[i][14] for i in inside-listed)/1e6))
for N in (1,2,3,4,6,8,12,20,40,1000):
    u=set()
    for k,a,n,ta,tn in P:
        if tn: u|=set(seq[a:a+(marks[ta+N]&0xffff if tn>N else n)])
    print('until text %4d: %5d pictures, %6.1f MB packed (%5.1f MB of it not kept now)'%(N,len(u),sum(T[i][14] for i in u)/1e6,sum(T[i][14] for i in u-inside)/1e6))
