# how well the battle's hit shapes match what is drawn (numbers only): battleshapes.py
import UnityPy, numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip()
env=UnityPy.load(G+'/resources.assets',G+'/sharedassets0.assets',G+'/sharedassets6.assets',G+'/globalgamemanagers.assets')
want={'player1-1','Enemy1','heart','enemy_bullet','player_bullet'}
for name,f in list(env.files.items()):
    if not hasattr(f,'objects'): continue
    for o in list(f.objects.values()):
        if o.type.name!='GameObject': continue
        try: g=o.read()
        except Exception: continue
        if g.m_Name not in want: continue
        sp=poly=tr=None
        for c in g.m_Component:
            q=c.component.deref(); k=q.type.name
            if k=='SpriteRenderer':
                r=q.read(); sp=r.m_Sprite.read() if r.m_Sprite else None
            elif k=='PolygonCollider2D': poly=q.read_typetree()
            elif k=='Transform': tr=q.read()
        if not sp or not poly: continue
        a=np.array(sp.image.convert('RGBA'))[...,3]>127; H,W=a.shape; ppu=sp.m_PixelsToUnits; off=sp.m_RD.textureRectOffset; ox=off.x-sp.m_Pivot.x*sp.m_Rect.width; oy=off.y-sp.m_Pivot.y*sp.m_Rect.height; s=tr.m_LocalScale.x; ys,xs=np.where(a); k=s/ppu
        m=Image.new('1',(W,H),0); d=ImageDraw.Draw(m); n=0; px=[]
        for path in poly['m_Points']['m_Paths']:
            q=[((p['x']+poly['m_Offset']['x'])*ppu-ox, H-((p['y']+poly['m_Offset']['y'])*ppu-oy)) for p in path]; n+=len(q); px+=q; d.polygon(q,fill=1)
        m=np.array(m); both=(m&a).sum(); X=[p[0] for p in px]; Y=[p[1] for p in px]
        print('%-13s sheet %dx%d scale %.2f | drawn %.2f x %.2f units, hit shape %.2f x %.2f | shape: %.0f %% of it is drawn, it covers %.0f %% of the drawing | %d corners'%(g.m_Name,W,H,s,(xs.max()+1-xs.min())*k,(ys.max()+1-ys.min())*k,(max(X)-min(X))*k,(max(Y)-min(Y))*k,100*both/max(1,m.sum()),100*both/max(1,a.sum()),n))
