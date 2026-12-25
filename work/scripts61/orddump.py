# orddump.py <order.bin> <textures.pack> <name> [from to]: the stored list of one story, with sizes
import struct,sys,zlib
b=open(sys.argv[1],'rb').read(); _,_,ng,_,np,ne,nt=struct.unpack('<4sIIIIII',b[:28]); P={}
for i in range(np): k,a,n,ta,tn=struct.unpack('<IIIII',b[28+20*i:48+20*i]); P[k]=(a,n)
seq=struct.unpack('<%dH'%ne,b[28+20*np:28+20*np+2*ne]); f=open(sys.argv[2],'rb'); f.read(16); T=[struct.unpack('<qIHHHHHHHHBBBBIIQ',f.read(48)) for _ in range(ng)]
a,n=P[zlib.crc32(sys.argv[3].encode())]; lo,hi=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>4 else (0,n)
for i in range(lo,min(hi,n)):
  if seq[a+i]>=0xF000: print(i,'port',seq[a+i]-0xF000); continue
  e=T[seq[a+i]]; print(i,seq[a+i],'%dx%d/%d %.2f MB'%(e[8],e[9],e[13]&15,e[15]/1e6))
