"""scene_sprites.py <Ntraholic_Data> <level file>...: every sprite renderer of a scene: object path, sprite, picture, size in the picture, pixels per unit, scale, screen pixels of the Vita per picture pixel (camera size from the scene)"""
import sys, os
import UnityPy
G=sys.argv[1]
for lv in sys.argv[2:]:
    env=UnityPy.load(os.path.join(G,lv)); af=[a for a in env.assets if a.name==lv][0] if hasattr(env,'assets') else None
    obs={o.path_id:o for o in env.objects if o.assets_file.name==lv}
    names={}; tr={}; cam=[]
    for o in obs.values():
        if o.type.name=='GameObject': d=o.read(check_read=False); names[o.path_id]=d.m_Name
    par={}; goof={}; sc={}; pos={}
    for o in obs.values():
        if o.type.name in('Transform','RectTransform'):
            d=o.read(check_read=False); par[o.path_id]=d.m_Father.m_PathID; goof[o.path_id]=d.m_GameObject.m_PathID; sc[o.path_id]=(d.m_LocalScale.x,d.m_LocalScale.y); pos[o.path_id]=(d.m_LocalPosition.x,d.m_LocalPosition.y); tr[d.m_GameObject.m_PathID]=o.path_id
        if o.type.name=='Camera': d=o.read(check_read=False); cam.append((names.get(d.m_GameObject.m_PathID),round(getattr(d,'orthographic_size',getattr(d,'m_orthographicSize',0)) if hasattr(d,'orthographic_size') else 0,2)))
    print('==',lv,'cameras',cam)
    def path(t):
        r=[]
        while t: r.append(names.get(goof[t],'?')); t=par.get(t,0)
        return '/'.join(reversed(r))
    def scale(t):
        x=y=1
        while t: x*=sc[t][0]; y*=sc[t][1]; t=par.get(t,0)
        return x,y
    for o in obs.values():
        if o.type.name=='SpriteRenderer':
            d=o.read(check_read=False); g=d.m_GameObject.m_PathID; t=tr.get(g,0); p=d.m_Sprite
            if not p.m_PathID: continue
            try: s=p.deref().read(check_read=False)
            except Exception as e: print('  ',path(t),'sprite?',repr(e)[:60]); continue
            r=s.m_Rect; q=s.m_RD.texture; x=scale(t); print('  %-60s %-34s tex %s:%d %dx%d ppu %.0f scale %.3f %.3f  px/unit %.1f'%(path(t)[-60:],s.m_Name[:34],q.m_FileID,q.m_PathID,r.width,r.height,s.m_PixelsToUnits,x[0],x[1],s.m_PixelsToUnits/max(1e-6,abs(x[0]))))
