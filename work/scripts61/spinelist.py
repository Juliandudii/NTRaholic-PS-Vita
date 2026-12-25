# which Spine data assets exist, how large their files are and which scenes refer to them; prints numbers only
import sys, os, UnityPy, collections
G = sys.argv[1]
env = UnityPy.load(G)
mono = {}; text = {}
for o in env.objects:
    t = o.type.name
    if t == 'TextAsset':
        try: d = o.read(); s = d.m_Script; n = len(s) if s else 0
        except Exception: continue
        b = s if isinstance(s, str) else ''
        if n > 20000 and ('"bones"' in b[:4000] or '"skeleton"' in b[:300]): text[(o.assets_file.name, o.path_id)] = (n, b.count(','), d.m_Name.endswith('.skel'))
print(len(text), 'skeleton files in JSON:', sorted((v[0] for v in text.values()), reverse=True))
by = collections.Counter(k[0] for k in text); print(by)
