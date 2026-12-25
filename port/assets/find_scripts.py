"""Lists which script classes the game's scenes and prefabs use, and how often. The C# translator starts from this list.
usage: python find_scripts.py <Ntraholic_Data> <out.json>"""
import sys, os, json, struct
from collections import Counter
import UnityPy

data, out = sys.argv[1:3]


def load(name):
    env = UnityPy.load(os.path.join(data, name))
    return [x for x in env.files.values() if hasattr(x, "objects")][0]


scripts, used = {}, {}
for o in load("globalgamemanagers.assets").objects.values():
    if o.type.name == "MonoScript":
        t = o.read_typetree(); scripts[o.path_id] = (t["m_AssemblyName"].replace(".dll", ""), ".".join(x for x in (t["m_Namespace"], t["m_ClassName"]) if x))
for name in sorted(os.listdir(data)):
    if not (name.endswith(".assets") or name.startswith("level")) or name.endswith(".resS"):
        continue
    f = load(name); others = [os.path.basename(e.path).lower() for e in f.externals]; n = Counter()
    for o in f.objects.values():
        if o.type.name == "MonoBehaviour":
            _, _, _, file, pid = struct.unpack_from("<iqB3xiq", o.get_raw_data(), 0)      # game object, enabled, script
            known = file and others[file - 1] == "globalgamemanagers.assets"
            n[scripts.get(pid) if known and pid in scripts else ("?", f"?{file}:{pid}")] += 1
    used[name] = [[a, k, c] for (a, k), c in n.items()]
json.dump(used, open(out, "w"))
print(sum(len(v) for v in used.values()), "entries,", len({k for v in used.values() for _, k, _ in v}), "different scripts")
