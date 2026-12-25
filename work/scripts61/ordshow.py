import struct,sys
pack,f=sys.argv[1:3]; 
with open(pack,'rb') as h:
    _,_,n,_=struct.unpack('<4sIII',h.read(16)); T=[struct.unpack('<qIHHHHHHHHBBBBIIQ',h.read(48)) for _ in range(n)]
tot=0; seen=set()
for l in open(f):
    if l.startswith('place'): print(l.strip(), '(%d pictures, %.1f MB so far)'%(len(seen),tot/1e6)); continue
    if l.startswith("line"): continue
    i,fr=map(int,l.split())
    if i>=n: continue
    if i not in seen: seen.add(i); tot+=T[i][15]
    if len(sys.argv)>3 and int(sys.argv[3])<=fr<=int(sys.argv[4]): print(fr,i,T[i][8],T[i][9],'v',T[i][13]&15,'%.2f MB'%(T[i][15]/1e6))
print(len(seen),'pictures, %.1f MB'%(tot/1e6))
