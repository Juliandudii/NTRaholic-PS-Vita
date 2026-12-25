# which places have Spine figures, and which skeleton files they use; numbers only
import sys, os, struct, UnityPy, collections
G = sys.argv[1]; env = UnityPy.load(*[os.path.join(G, f) for f in os.listdir(G) if f.startswith(('level', 'resources.assets', 'sharedassets', 'globalgamemanagers')) and not f.endswith(('.resS', '.resource'))])
names = {}; files = {f.name if hasattr(f, 'name') else k: f for k, f in env.files.items()}
def target(af, fid, pid):
    if fid == 0: return (af.name, pid)
    return (os.path.basename(af.externals[fid - 1].path).lower(), pid)
scripts = {}
for o in env.objects:
    if o.type.name == 'MonoScript': d = o.read(); scripts[(o.assets_file.name.lower(), o.path_id)] = d.m_ClassName
use = collections.defaultdict(list); data = {}
for o in env.objects:
    if o.type.name != 'MonoBehaviour': continue
    r = o.get_raw_data(); fid, pid = struct.unpack_from('<iq', r, 16); t = target(o.assets_file, fid, pid); c = scripts.get((t[0].lower(), t[1]))
    if c and c.startswith('Skeleton'):
        if c == 'SkeletonDataAsset': data[(o.assets_file.name.lower(), o.path_id)] = r
        else: # the data asset is one of the first references behind the header
            n = struct.unpack_from('<i', r, 28)[0]; p = 32 + (n + 3 & ~3); f2, p2 = struct.unpack_from('<iq', r, p); use[(o.assets_file.name, c)].append(target(o.assets_file, f2, p2))
for k, v in sorted(use.items()): print(k, len(v), 'using', len(set(v)), 'files', [('%s' % (x[0][:9]), x[1]) for x in set(v)][:8])
print(len(data), 'data assets')
