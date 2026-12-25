"""stage.py <Ntraholic_Data>: the bare balcony in pixels of the drawings (100 per unit), put together from the game's own sprites (furniture and the clothed figure only) -> v2/67/stage/balcony.png + places"""
import sys, os, json; import UnityPy; from PIL import Image
G=sys.argv[1]; OUT='/tmp/claude-0/s/686048721286/scratchpad/v2/67/stage'; os.makedirs(OUT,exist_ok=True); lv='level3'
env=UnityPy.load(os.path.join(G,lv)); obs={o.path_id:o for o in env.objects if o.assets_file.name==lv}
names={}; T={}; of={}
for o in obs.values():
    if o.type.name=='GameObject': names[o.path_id]=o.read(check_read=False).m_Name
for o in obs.values():
    if o.type.name in('Transform','RectTransform'): d=o.read(check_read=False); T[o.path_id]=(d.m_Father.m_PathID,d.m_GameObject.m_PathID,d.m_LocalPosition,d.m_LocalScale); of[d.m_GameObject.m_PathID]=o.path_id
def path(t):
    r=[]
    while t: r.append(names.get(T[t][1],'?')); t=T[t][0]
    return '/'.join(reversed(r))
def world(t):
    x=y=0; a=b=1; c=[]
    while t: c.append(t); t=T[t][0]
    for k in reversed(c): p,s=T[k][2],T[k][3]; x+=p.x*a; y+=p.y*b; a*=s.x; b*=s.y
    return x,y,a,b
items=[]
for o in obs.values():
    if o.type.name!='SpriteRenderer': continue
    d=o.read(check_read=False); t=of.get(d.m_GameObject.m_PathID,0); p=path(t)
    if not (p.startswith('sprites/furnitures_ryun/') or p.startswith('sprites/idle_ppl/balcony_ryunosuke')) or not d.m_Sprite.m_PathID: continue
    s=d.m_Sprite.deref().read(check_read=False); im=s.image.convert('RGBA'); x,y,a,b=world(t); c=d.m_Color
    items.append((d.m_SortingLayer,d.m_SortingOrder,p,im,x,y,a,b,s.m_Pivot.x,s.m_Pivot.y,s.m_Rect.width,s.m_Rect.height,(c.r,c.g,c.b,c.a),s.m_RD.textureRectOffset.x,s.m_RD.textureRectOffset.y))
items.sort(key=lambda i:(i[0],i[1])); CX,CY,H=-1.16,-.30,3.24; W=H*16/9; w,h=round(W*200),round(H*200); st=Image.new('RGBA',(w,h),(222,226,222,255)); places={}
for l,k,p,im,x,y,a,b,px,py,rw,rh,c,ox,oy in items:
    if p.endswith(('clothes_bag','part-Slice 20')): continue
    q=im.resize((max(1,round(im.width*a)),max(1,round(im.height*b))),Image.NEAREST) if abs(a-1)+abs(b-1)>.01 else im
    X=(x-(CX-W))*100-px*rw*a; Y=((CY+H)-y)*100-(1-py)*rh*b; X+=ox*a; Y+=(rh-oy-im.height)*b; print('%2d %4d %-52s %4dx%-4d at %7.1f %7.1f  colour %s  pic %s'%(l,k,p[-52:],rw,rh,X,Y,tuple(round(v,2) for v in c),im.size))
    if im.size!=(int(rw),int(rh)): pass
    if c[3]<1 or min(c[:3])<1: r,g,bb,al=q.split(); q=Image.merge('RGBA',(r.point(lambda v:int(v*c[0])),g.point(lambda v:int(v*c[1])),bb.point(lambda v:int(v*c[2])),al.point(lambda v:int(v*c[3]))))
    st.alpha_composite(q,(max(0,round(X)),max(0,round(Y))),(max(0,-round(X)),max(0,-round(Y)))) if X>-q.width and Y>-q.height and X<w and Y<h else None
    places[p]=[X,Y,rw*a,rh*b]
st.convert('RGB').save(OUT+'/balcony.png'); json.dump(places,open(OUT+'/places.json','w')); print(st.size)
