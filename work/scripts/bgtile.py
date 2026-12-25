import UnityPy, sys, os, numpy as np
from PIL import Image
env=UnityPy.load(os.path.join(sys.argv[1],'resources.assets'))
for o in env.objects:
    if o.type.name=='Sprite':
        d=o.read()
        if d.m_Name in ('bg_night','bg_day'):
            im=d.image.convert('RGB'); a=np.asarray(im).astype(int); print(d.m_Name,o.path_id,im.size,d.m_PixelsToUnits,'left/right edge difference',np.abs(a[:,0]-a[:,-1]).mean(),'neighbours inside',np.abs(a[:,0]-a[:,1]).mean())
            w,h=im.size; t=Image.new('RGB',(w,h//2)); s=im.resize((w//2,h//2)); t.paste(s,(0,0)); t.paste(s,(w//2,0)); t.save(sys.argv[2]+'/'+d.m_Name+'_%d.png'%o.path_id)
