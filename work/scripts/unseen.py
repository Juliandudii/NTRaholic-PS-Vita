import glob,struct,collections,zlib,os,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'
d=open(S+'vdata/textures.pack','rb'); m,v,n,s=struct.unpack('<4sIII',d.read(16)); E=[struct.unpack('<qIHHHHHHHHBBBBIIQ',d.read(48)) for _ in range(n)]
G=open(S+'G.txt').read().strip(); names={zlib.crc32(f.lower().encode()):f for r,_,fs in os.walk(G) for f in fs}
big=[i for i,e in enumerate(E) if e[14]>50000]; seen=set()
for f in glob.glob(S+'v2/60/ord/*.ord'): seen|={int(l.split()[0]) for l in open(f) if l[0]!='p'}
C=collections.Counter(); Z=collections.Counter()
for i,e in enumerate(E):
    k=(names.get(e[1],'?'),'large' if e[14]>50000 else 'small','seen' if i in seen else 'not seen'); C[k]+=1; Z[k]+=e[14]
for k in sorted(C): print('%-26s %-6s %-9s %5d  %.1f MB'%(k+(C[k],Z[k]/1e6)))
json=[ (names.get(E[i][1]),E[i][0]) for i in big if i not in seen]; open(S+'v2/60/unseen.txt','w').write('\n'.join('%s %d'%x for x in json))
