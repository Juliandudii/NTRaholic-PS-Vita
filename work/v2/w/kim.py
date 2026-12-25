import UnityPy, sys, os, glob
from PIL import Image
G,O=sys.argv[1:3]; hit=[]
for f in sorted(glob.glob(G+'/level*'))+sorted(glob.glob(G+'/*.assets')):
    if f.endswith('.resS'): continue
    try: env=UnityPy.load(f)
    except Exception as e: print(f,e); continue
    for o in env.objects:
        if o.type.name!='Sprite': continue
        d=o.read(); r=d.m_Rect
        if d.m_Name in ('1','2','3') and 380<=r.height<=560 and 110<=r.width<=260: hit.append((os.path.basename(f),o.path_id,d.m_Name,int(r.width),int(r.height),d.m_PixelsToUnits,d.m_RD.texture.m_PathID))
for h in hit: print(h)
