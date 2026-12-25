"""Lists every method the game's data calls by name: UnityEvent persistent calls and animation events.
The C# translator keeps these methods although no code calls them directly.
usage: python find_named_calls.py <Ntraholic_Data> <file inside it> <out.json>"""
import sys, os, json, struct
from collections import Counter
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

data, name, out = sys.argv[1:4]
gen = TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(data, "Managed"))
env = UnityPy.load(os.path.join(data, name)); env.typetree_generator = gen
sf = [x for x in env.files.values() if hasattr(x, "objects")][0]
calls, events, failed = Counter(), Counter(), Counter()

def walk(v):
    if isinstance(v, dict):
        pc = v.get("m_PersistentCalls")
        if isinstance(pc, dict):
            for c in pc.get("m_Calls", []):
                a = c.get("m_Arguments", {})
                calls[(c.get("m_TargetAssemblyTypeName", ""), c.get("m_MethodName", ""), c.get("m_Mode", 0), a.get("m_ObjectArgumentAssemblyTypeName", ""), c.get("m_CallState", 0))] += 1
        for x in v.values(): walk(x)
    elif isinstance(v, list):
        for x in v: walk(x)

for o in sf.objects.values():
    t = o.type.name
    if t == "AnimationClip":
        for e in o.read_typetree().get("m_Events", []): events[e["functionName"]] += 1
    elif t == "MonoBehaviour":
        raw = o.get_raw_data()
        if b"m_" not in raw and b", " not in raw: continue      # a persistent call always stores an assembly-qualified name
        try: walk(o.read_typetree())
        except Exception as e: failed[type(e).__name__] += 1
json.dump({"file": name, "calls": [list(k) + [n] for k, n in calls.items()], "events": events, "failed": failed}, open(out, "w"))
