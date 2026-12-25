import UnityPy, sys, os
from PIL import Image
env=UnityPy.load(os.path.join(sys.argv[1],'resources.assets'))
for o in env.objects:
    if o.type.name=='Sprite' and o.path_id in (7951,6708,8437,8335,5446,7963,8440,6564):
        d=o.read(); im=d.image.convert('RGBA'); print(o.path_id,d.m_Name,im.size,d.m_PixelsToUnits)
        b=Image.new('RGBA',im.size,(90,110,160,255)); b.alpha_composite(im); b.resize((im.width*3,im.height*3),0).convert('RGB').save(sys.argv[2]+'/ride_%d.png'%o.path_id)
