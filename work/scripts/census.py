import sys, os, collections, UnityPy
from UnityPy.helpers import TypeTreeHelper
path = sys.argv[1]
env = UnityPy.load(path)
name = os.path.basename(path)
cnt = collections.Counter(); size = collections.Counter()
for sf in [f for f in env.files.values()]:
    if not hasattr(sf,'objects'): continue
    print(f"## {name} unity={sf.unity_version} platform={sf.target_platform} typetree={sf._enable_type_tree} objects={len(sf.objects)} externals={[e.path for e in sf.externals]}")
    for o in sf.objects.values():
        cnt[o.type.name]+=1; size[o.type.name]+=o.byte_size
for k,v in cnt.most_common(): print(f"{k:32s} {v:8d} {size[k]/1e6:10.3f} MB")
