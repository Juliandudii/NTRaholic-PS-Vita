# clipframes.py <data folder> <out folder> <file> <clip>...: saves the sprites an animation clip shows
import sys, os, UnityPy
data, out, name = sys.argv[1:4]
env = UnityPy.load(*[os.path.join(data, f) for f in (name, "globalgamemanagers.assets", "resources.assets", "sharedassets0.assets", "sharedassets1.assets", "sharedassets2.assets") if f == name or True])
want = set(sys.argv[4:])
for path, f in env.files.items():
    if os.path.basename(path) != name: continue
    for o in f.objects.values():
        if o.type.name != "AnimationClip": continue
        c = o.read()
        if c.m_Name not in want: continue
        for i, p in enumerate(c.m_ClipBindingConstant.pptrCurveMapping):
            s = p.read(); im = s.image; im.save(os.path.join(out, f"{c.m_Name}_{i}.png")); print(c.m_Name, i, s.m_Name, im.size, "ppu", s.m_PixelsToUnits, "pivot", round(s.m_Pivot.x, 3), round(s.m_Pivot.y, 3), "tex", s.m_RD.texture.read().m_Name)
