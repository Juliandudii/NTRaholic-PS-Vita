import sys,os,collections,struct,UnityPy
G=sys.argv[1]; tot=collections.Counter(); n=collections.Counter(); fm=collections.Counter(); names={}
for f in ['level%d'%i for i in range(8)]+['resources.assets']+['sharedassets%d.assets'%i for i in range(8)]:
    p=os.path.join(G,f)
    if not os.path.exists(p): continue
    env=UnityPy.load(p); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    for o in sf.objects.values():
        if o.type.name!='AudioClip': continue
        t=o.read_typetree(); r=t['m_Resource']; 
        with open(os.path.join(G,os.path.basename(r['m_Source'])),'rb') as h: h.seek(r['m_Offset']); b=h.read(min(200,r['m_Size']))
        magic,ver,cnt,shs,nts,ds,mode=struct.unpack('<4sIIIIII',b[:28]); k=(f,'load',t['m_LoadType'],'fmt',t['m_CompressionFormat'],'mode',mode,'ch',t['m_Channels'],'hz',t['m_Frequency'],'cnt',cnt)
        tot[k]+=r['m_Size']; n[k]+=1; fm[k]+=t['m_Length']
for k,v in tot.most_common(40): print(n[k],round(v/1e6,1),'MB',round(fm[k]/60,1),'min',k)
