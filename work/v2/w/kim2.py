import UnityPy, sys, os
import numpy as np
from PIL import Image
G,O=sys.argv[1:3]; env=UnityPy.load(os.path.join(G,'resources.assets')); ids=(6393,6350,6700,8219,6941,7284,8166,5303,8231)
for o in env.objects:
    if o.type.name=='Sprite' and o.path_id in ids:
        im=o.read().image.convert('RGBA'); a=np.asarray(im).astype(int); m=a[...,3]>200; blue=(a[...,2]>a[...,0]+8)&m; skin=(a[...,0]>200)&(a[...,2]<a[...,0]-40)&(a[...,1]>150)&m
        print(o.path_id, im.size, 'body %d blue %.2f skin %.2f'%(m.sum(), blue.sum()/m.sum(), skin.sum()/m.sum()))
        if blue.sum()/m.sum()>.35: im.save(O+f'/robe_{o.path_id}.png')
