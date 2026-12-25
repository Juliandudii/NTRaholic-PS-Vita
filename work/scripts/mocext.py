# which file does external 2 name in each data file, and where is object 318
import sys,os,UnityPy
G=sys.argv[1]
for f in sys.argv[2:]:
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    print(f,[e.path for e in sf.externals][:6])
