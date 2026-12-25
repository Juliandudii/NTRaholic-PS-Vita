# lists every picture (sprite) used by UI objects below given names in a scene file: texture size, sprite rect, border, drawn size
import sys, UnityPy
G, lev, *names = sys.argv[1:]
env = UnityPy.load(f'{G}/{lev}')
import collections
objs = {o.path_id: o for o in env.file.objects.values()} if hasattr(env.file, 'objects') else {}
gos = {}
for o in env.objects:
    if o.type.name == 'GameObject':
        pass
print(len(env.objects))
