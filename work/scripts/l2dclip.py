import sys,os,json,glob,UnityPy
G,S=sys.argv[1:3]; H=set()
for p in glob.glob(S+'/l2dhash_*.json'): H|=set(json.load(open(p)))
hit={}
for f in ('resources.assets','sharedassets0.assets','sharedassets2.assets','sharedassets7.assets','level2','level7'):
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; n=0
    for o in sf.objects.values():
        if o.type.name!='AnimationClip': continue
        t=o.read_typetree()
        for b in t['m_ClipBindingConstant']['genericBindings']:
            n+=1
            if b['path'] in H: hit[(t['m_Name'],b['path'],b['typeID'],b['attribute'])]=1
    print(f,'bindings',n)
print('bindings that hit a drawable part:',len(hit),list(hit)[:10])
