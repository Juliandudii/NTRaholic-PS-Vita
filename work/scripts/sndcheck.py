import struct,sys,zlib,os,UnityPy,io,soundfile
G,V=sys.argv[1:3]; d=open(V+'/sounds.pack','rb').read(); m,v,n,st=struct.unpack('<4sIII',d[:16]); E={}
for i in range(n):
    pid,crc,rate,fr,ch,size,_,off=struct.unpack_from('<qIIIIIIQ',d,16+40*i); E[(crc,pid)]=(rate,fr,ch,size,off)
bad=0; tot=0; dec=0
for f in ('resources.assets','sharedassets0.assets'):
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; c=zlib.crc32(f.encode())
    for o in sf.objects.values():
        if o.type.name!='AudioClip': continue
        t=o.read_typetree(); e=E.get((c,o.path_id)); tot+=1
        if not e or abs(e[1]/e[0]-t['m_Length'])>.02: bad+=1; print('length',t['m_Name'],e and e[1]/e[0],t['m_Length'])
        elif tot%40==0:
            x,r=soundfile.read(io.BytesIO(d[e[4]:e[4]+e[3]])); dec+=len(x)==e[1] and r==e[0]
print('clips',tot,'wrong length',bad,'decoded samples ok',dec,'of',tot//40)
