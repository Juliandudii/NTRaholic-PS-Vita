import UnityPy, sys, os
G,out=sys.argv[1:3]; ids={int(x) for x in sys.argv[3:]}
env=UnityPy.load(os.path.join(G,'resources.assets')); f=next(iter(env.files.values()))
for i in ids:
    d=f.objects[i].read(); d.image.save(os.path.join(out,f'{i}_{d.m_Name}.png')); print(i,d.m_Name,d.image.size)
