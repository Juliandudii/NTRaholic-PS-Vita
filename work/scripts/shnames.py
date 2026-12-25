import sys,os,UnityPy
for f in sorted(os.listdir(sys.argv[1])):
    if not (f.endswith('.assets') or f=='globalgamemanagers'): continue
    env=UnityPy.load(os.path.join(sys.argv[1],f))
    for o in env.objects:
        if o.type.name=='Shader':
            n=o.read_typetree()['m_ParsedForm']['m_Name']
            if 'TextMesh' in n: print(f,o.path_id,n)
