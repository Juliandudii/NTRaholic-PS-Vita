import sys, UnityPy, json
env = UnityPy.load(sys.argv[1])
want = set(sys.argv[2].split(','))
def clip(x, n=int(sys.argv[3]) if len(sys.argv)>3 else 40):
    if isinstance(x, dict): return {k: clip(v,n) for k,v in x.items()}
    if isinstance(x, (list,tuple)): return [clip(v,n) for v in x[:n]] + ([f'...+{len(x)-n}'] if len(x)>n else [])
    if isinstance(x, (bytes,bytearray)): return f'<{len(x)} bytes>'
    return x
for o in env.objects:
    if o.type.name in want:
        try: t=o.read_typetree(); print(f"=== {o.type.name}"); print(json.dumps(clip(t), indent=1, default=str, ensure_ascii=False))
        except Exception as e: print("ERR", o.type.name, repr(e)[:300])
