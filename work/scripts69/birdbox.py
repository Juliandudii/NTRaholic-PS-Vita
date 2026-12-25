# how large the courier looks and how large the game thinks they are (numbers, then a small picture with both outlines)
import UnityPy, json, numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); env=UnityPy.load(G+'/resources.assets', G+'/sharedassets5.assets'); f=[x for n,x in env.files.items() if n.endswith('resources.assets')][0]; objs=f.objects
P=json.load(open(S+'/v2/69/ridepaths.json')); pid=P['flappy_bird_prefab/player/bird0_0'][0][1]; go=objs[pid].read(); tf=None
for c in go.m_Component:
    p=c.component; o=p.deref()
    if o.type.name=='SpriteRenderer':
        sr=o.read(); sp=sr.m_Sprite.read(); im=sp.image; print('sprite',sp.m_Name,im.size,'ppu',sp.m_PixelsToUnits,'pivot',sp.m_Pivot.x,sp.m_Pivot.y,'rect',sp.m_Rect.width,sp.m_Rect.height)
    if o.type.name=='CapsuleCollider2D': cc=o.read(); print('capsule',cc.m_Size.x,cc.m_Size.y,cc.m_Offset.x,cc.m_Offset.y,cc.m_Direction)
    if o.type.name=='Animator': print('animator')
a=np.array(im.convert('RGBA'))[...,3]>40; ys,xs=np.where(a); ppu=sp.m_PixelsToUnits; W,H=im.size; print('opaque px',xs.min(),xs.max(),ys.min(),ys.max())
k=4/ppu; off=sp.m_RD.textureRectOffset; print('offset',off.x,off.y); ox=off.x-sp.m_Pivot.x*sp.m_Rect.width; oy=off.y-sp.m_Pivot.y*sp.m_Rect.height
print('looks (world units from the middle): x %.2f..%.2f  y %.2f..%.2f'%((xs.min()+ox)*k,(xs.max()+1+ox)*k,(H-1-ys.max()+oy)*k,(H-ys.min()+oy)*k))
w,h=cc.m_Size.x*4,cc.m_Size.y*4; cx,cy=cc.m_Offset.x*4,cc.m_Offset.y*4; print('box: x %.2f..%.2f  y %.2f..%.2f'%(cx-w/2,cx+w/2,cy-h/2,cy+h/2))
z=12; big=im.convert('RGBA').resize((W*z,H*z),0); bg=Image.new('RGBA',(W*z,H*z),(60,90,140,255)); bg.alpha_composite(big); d=ImageDraw.Draw(bg); X=lambda u:(u/k-ox)*z; Y=lambda v:(H-(v/k-oy))*z; d.rounded_rectangle([X(cx-w/2),Y(cy+h/2),X(cx+w/2),Y(cy-h/2)],radius=w/2/k*z,outline=(255,60,60,255),width=3); bg.save(S+'/v2/69/rd/birdbox.png'); print(bg.size)
