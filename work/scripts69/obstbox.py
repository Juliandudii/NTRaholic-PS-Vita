# traffic lights and signs with the shapes the game uses for collisions
import UnityPy, json, numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); env=UnityPy.load(G+'/resources.assets'); f=[x for n,x in env.files.items() if n.endswith('resources.assets')][0]; objs=f.objects
P=json.load(open(S+'/v2/69/ridepaths.json')); out=[]
def T(pid): return objs[pid].read_typetree()
def walk(pid,x,y,sx,sy,draw,first=False):
    go=objs[pid].read(); tt=None; items=[]
    for c in go.m_Component:
        p=c.component; o=p.deref(); n=o.type.name
        if n=='Transform': tt=o.read_typetree()
        else: items.append((n,o))
    lp,ls=tt['m_LocalPosition'],tt['m_LocalScale']
    X=0 if first else x+lp['x']*sx; Y=0 if first else y+lp['y']*sy; SX,SY=sx*ls['x'],sy*ls['y']
    if not go.m_IsActive: return
    for n,o in items:
        if n=='SpriteRenderer':
            sr=o.read()
            if sr.m_Sprite and sr.m_Sprite.path_id: sp=sr.m_Sprite.read(); draw.append(('s',sp,X,Y,SX,SY,sr.m_FlipX,sr.m_FlipY))
        if n=='BoxCollider2D': u=o.read_typetree(); draw.append(('b',u,X,Y,SX,SY))
        if n=='PolygonCollider2D': u=o.read_typetree(); draw.append(('p',u,X,Y,SX,SY))
    for c in tt['m_Children']: walk(T(c['m_PathID'])['m_GameObject']['m_PathID'],X,Y,SX,SY,draw)
Z=54*1.6; tiles=[]
for k in ['pipe_up','stop_sign variant','x_sign variant','40km_sign variant']:
    d=[]; walk(P['flappy_bird_prefab/item/'+k][0][1],0,0,1,1,d,True); W,H=int(4.4*Z),int(6.2*Z); cy=1.2 if k=='pipe_up' else 1.6; y0={'pipe_up':5.2}.get(k,2.2)
    im=Image.new('RGBA',(W,H),(51,105,162,255)); dr=ImageDraw.Draw(im); px=lambda x:(x+2.2)*Z; py=lambda y:H/2-(y-y0)*Z
    for e in d:
        if e[0]!='s': continue
        sp,X,Y,SX,SY,fx,fy=e[1:]; g=sp.image.convert('RGBA'); ppu=sp.m_PixelsToUnits; off=sp.m_RD.textureRectOffset; ox=off.x-sp.m_Pivot.x*sp.m_Rect.width; oy=off.y-sp.m_Pivot.y*sp.m_Rect.height; w,h=g.size; a=X+ox*SX/ppu; b=X+(ox+w)*SX/ppu; c0=Y+oy*SY/ppu; c1=Y+(oy+h)*SY/ppu
        if SX<0: g=g.transpose(0)
        if SY<0: g=g.transpose(1)
        g=g.resize((max(1,int(abs(b-a)*Z)),max(1,int(abs(c1-c0)*Z))),0); im.alpha_composite(g,(max(0,int(px(min(a,b)))),max(0,int(py(max(c0,c1)))))) if px(min(a,b))>=0 and py(max(c0,c1))>=0 else im.paste(g,(int(px(min(a,b))),int(py(max(c0,c1)))),g)
        print(k,'sprite',sp.m_Name,g.size,'x %.2f..%.2f y %.2f..%.2f'%(min(a,b),max(a,b),min(c0,c1),max(c0,c1)))
    for e in d:
        if e[0]=='b': u,X,Y,SX,SY=e[1:]; o,s=u['m_Offset'],u['m_Size']; cx,cy_=X+o['x']*SX,Y+o['y']*SY; w,h=abs(s['x']*SX),abs(s['y']*SY); dr.rectangle([px(cx-w/2),py(cy_+h/2),px(cx+w/2),py(cy_-h/2)],outline=(255,60,60,255),width=3)
        if e[0]=='p':
            u,X,Y,SX,SY=e[1:]; o=u['m_Offset']
            for pa in u['m_Points']['m_Paths']: q=[(px(X+(v['x']+o['x'])*SX),py(Y+(v['y']+o['y'])*SY)) for v in pa]; dr.line(q+[q[0]],fill=(255,60,60,255),width=3)
    tiles.append(im)
sheet=Image.new('RGBA',(sum(t.width for t in tiles)+30,tiles[0].height)); x=0
for t in tiles: sheet.paste(t,(x,0)); x+=t.width+10
sheet.save(S+'/v2/69/rd/obstbox.png'); print(sheet.size)
