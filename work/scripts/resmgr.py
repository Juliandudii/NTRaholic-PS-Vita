import sys, os, json, UnityPy
from collections import Counter, defaultdict
G=sys.argv[1]
env=UnityPy.load(os.path.join(G,'globalgamemanagers'))
sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
for o in env.objects:
    if o.type.name=='ResourceManager':
        t=o.read_typetree(); C=t['m_Container']; D=t.get('m_DependentAssets',[])
        print('container entries',len(C),'dependent',len(D))
        out=[]
        for k,p in C:
            fid=p['m_FileID']; fn='globalgamemanagers' if fid==0 else os.path.basename(sf.externals[fid-1].path).lower()
            out.append((k,fn,p['m_PathID']))
        json.dump(out,open('rescontainer.json','w'),ensure_ascii=False)
        dep=[]
        for d in D:
            a=d['m_Object']; fid=a['m_FileID']; fn='globalgamemanagers' if fid==0 else os.path.basename(sf.externals[fid-1].path).lower()
            dep.append(((fn,a['m_PathID']),[('globalgamemanagers' if x['m_FileID']==0 else os.path.basename(sf.externals[x['m_FileID']-1].path).lower(),x['m_PathID']) for x in d['m_Dependencies']]))
        json.dump(dep,open('resdeps.json','w'))
        c=Counter('/'.join(k.split('/')[:2]) for k,_,_ in out)
        for k,v in c.most_common(70): print(v,k)
