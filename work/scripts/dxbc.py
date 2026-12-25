# writes the D3D11 pixel/vertex programs of the named shaders to files
import sys,os,struct,UnityPy,lz4.block
G,out,f=sys.argv[1:4]; want=sys.argv[4:]
env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
for o in sf.objects.values():
    if o.type.name!='Shader': continue
    t=o.read_typetree(); n=t['m_ParsedForm']['m_Name']
    if n not in want: continue
    plats=t['platforms']; blob=bytes(t['compressedBlob'])
    for pi,p in enumerate(plats):
        offs=t['offsets'][pi]; cl=t['compressedLengths'][pi]; dl=t['decompressedLengths'][pi]
        if not isinstance(offs,list): offs,cl,dl=[offs],[cl],[dl]
        segs=[lz4.block.decompress(blob[a:a+b],uncompressed_size=c) for a,b,c in zip(offs,cl,dl)]
        s0=segs[0]; cnt,=struct.unpack_from('<I',s0,0)
        ent=[struct.unpack_from('<III',s0,4+12*i) for i in range(cnt)]
        k=0
        for i,(off,ln,seg) in enumerate(ent):
            d=segs[seg][off:off+ln]; j=d.find(b'DXBC')
            if j<0: continue
            size,=struct.unpack_from('<I',d,j+24); fn=os.path.join(out,n.replace('/','_').replace(' ','_')+f'_{p}_{i}.dxbc'); open(fn,'wb').write(d[j:j+size]); k+=1
        print(n,'platform',p,'programs',k)
    for si,ss in enumerate(t['m_ParsedForm']['m_SubShaders']):
        for pi,ps in enumerate(ss['m_Passes']):
            st=ps['m_State']; b=st['rtBlend0']
            print('  pass',si,pi,st['m_Name'],{k:(v['val'],v['name']) for k,v in b.items()},'zw',st['zWrite']['val'],'cull',st['culling']['val'],'alphaToMask',st['alphaToMask']['val'],'zt',st['zTest']['val'])
            for kind in('progVertex','progFragment'):
                for sp in ps[kind]['m_SubPrograms'][:12]: print('     ',kind,'blob',sp['m_BlobIndex'],'kw',sp.get('m_KeywordIndices') or sp.get('m_GlobalKeywordIndices'),sp.get('m_LocalKeywordIndices'),'type',sp['m_GpuProgramType'],'params',[ (v['m_NameIndex'],v['m_Index']) for v in sp.get('m_VectorParams',[])][:4])
            print('      names',[x for x in ps.get('m_NameIndices',[])][:30])
