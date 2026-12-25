import sys,os,collections,UnityPy
G=sys.argv[1]
for f in ['resources.assets','sharedassets0.assets','sharedassets2.assets','sharedassets5.assets','sharedassets6.assets','sharedassets7.assets','level2','level7']:
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    c=collections.Counter(); n=collections.Counter(); big=[]
    for o in sf.objects.values(): c[o.type.name]+=o.byte_size; n[o.type.name]+=1; big.append((o.byte_size,o.type.name)) if o.type.name=='AnimationClip' else 0
    print(f,[(k,round(v/1e6,2),n[k]) for k,v in c.most_common(7)],'largest clips',sorted(big)[-4:])
