import UnityPy, sys, os
import numpy as np
from PIL import Image, ImageFilter
G,O=sys.argv[1:3]; env=UnityPy.load(os.path.join(G,'resources.assets')); im={}
for o in env.objects:
    if o.type.name=='Sprite' and o.path_id in (6241,6263): im[o.path_id]=o.read().image.convert('RGBA')
im[6241].save(O+'/front_src.png'); im[6263].save(O+'/back.png'); print({k:v.size for k,v in im.items()})
