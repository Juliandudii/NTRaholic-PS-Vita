import sys,os,UnityPy,collections,struct
G=sys.argv[1]; env=UnityPy.load(os.path.join(G,sys.argv[2])); n0=nz=0; ex=0; bad=collections.Counter()
for o in env.objects:
    if o.type.name=='Sprite':
        s=o.read(); d=s.m_RD.m_VertexData; b=bytes(d.m_DataSize); nv=d.m_VertexCount; ch=[(q.stream,q.offset,q.format,q.dimension) for q in d.m_Channels]; tex=s.m_RD.texture.read(); t=s.m_RD.uvTransform
        off1=(12*nv+15)//16*16; uv=[struct.unpack_from('<2f',b,off1+i*8) for i in range(nv)]; pos=[struct.unpack_from('<3f',b,i*12) for i in range(nv)]; calc=[((p[0]*t.x+t.y)/tex.m_Width,(p[1]*t.z+t.w)/tex.m_Height) for p in pos]
        zero=all(u==(0,0) for u in uv); n0+=zero; nz+=not zero
        if not zero: bad['same' if all(abs(a[0]-c[0])<2e-3 and abs(a[1]-c[1])<2e-3 for a,c in zip(uv,calc)) else 'other']+=1
        if ex<3: ex+=1; print(s.m_Name,nv,len(b),[c for c in enumerate(ch) if c[1][3]],uv[:4],calc[:4])
print('zero',n0,'not zero',nz,dict(bad))
