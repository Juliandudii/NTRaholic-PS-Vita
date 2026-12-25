# World-space SpriteRenderer coverage at scene load, in units of "screens", clipped to the main orthographic camera (upper bound: sprite rectangles, no rotation).
import sys,os,json,UnityPy,math
G,S,i=sys.argv[1],sys.argv[2],int(sys.argv[3]); sfs={}
def get(f):
    f=f.lower()
    if f not in sfs:
        real=next((x for x in os.listdir(G) if x.lower()==f),None); env=UnityPy.load(os.path.join(G,real)) if real else None
        sfs[f]=[x for x in env.files.values() if hasattr(x,'objects')][0] if env else None
    return sfs[f]
L=f'level{i}'; sf=get(L); go={};tr={};sr=[];cam=[]
for o in sf.objects.values():
    n=o.type.name
    if n=='GameObject': go[o.path_id]=o.read_typetree()
    elif n in('Transform','RectTransform'): tr[o.path_id]=o.read_typetree()
    elif n=='SpriteRenderer': sr.append(o)
    elif n=='Camera': cam.append(o.read_typetree())
g2t={t['m_GameObject']['m_PathID']:k for k,t in tr.items()}
def qmul(a,b): return (a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2])
def rot(q,v):
    x,y,z,w=q; tx,ty,tz=2*(y*v[2]-z*v[1]),2*(z*v[0]-x*v[2]),2*(x*v[1]-y*v[0])
    return (v[0]+w*tx+y*tz-z*ty,v[1]+w*ty+z*tx-x*tz,v[2]+w*tz+x*ty-y*tx)
W={}
def world(t):
    if t==0: return ((0,0,0),(0,0,0,1),(1,1,1),True)
    if t in W: return W[t]
    d=tr[t]; P,Q,Z,A=world(d['m_Father']['m_PathID']); p=d['m_LocalPosition']; q=d['m_LocalRotation']; s=d['m_LocalScale']
    v=rot(Q,(p['x']*Z[0],p['y']*Z[1],p['z']*Z[2])); r=((P[0]+v[0],P[1]+v[1],P[2]+v[2]),qmul(Q,(q['x'],q['y'],q['z'],q['w'])),(Z[0]*s['x'],Z[1]*s['y'],Z[2]*s['z']),A and bool(go[d['m_GameObject']['m_PathID']]['m_IsActive']))
    W[t]=r; return r
cs=[(c,world(g2t[c['m_GameObject']['m_PathID']])) for c in cam if c['orthographic'] and c['m_TargetTexture']['m_PathID']==0]; cs=[c for c in cs if c[1][3] and c[0]['m_Enabled']] or cs
if not cs: print(f'[{i}] no orthographic camera'); sys.exit()
c,w=max(cs,key=lambda x:x[0]['orthographic size']); h=c['orthographic size']; hw=h*16/9; cx,cy=w[0][:2]; mask=c['m_CullingMask']['m_Bits']
tot=0;n=0;big=0;off=0;hid=0;ex=0
for o in sr:
    d=o.read_typetree(); t=g2t[d['m_GameObject']['m_PathID']]; P,Q,Z,A=world(t); p=d['m_Sprite']
    if not(A and d['m_Enabled'] and p['m_PathID']) or not (mask>>go[d['m_GameObject']['m_PathID']]['m_Layer'])&1: continue
    if d['m_Color']['a']<=0.004: hid+=1; continue
    f=L if p['m_FileID']==0 else os.path.basename(sf.externals[p['m_FileID']-1].path).lower(); s=get(f).objects.get(p['m_PathID']) if get(f) else None
    if s is None: continue
    s=s.read_typetree(); r=s['m_Rect']; ppu=s['m_PixelsToUnits']; pv=s['m_Pivot']; sw,sh=abs(r['width']/ppu*Z[0]),abs(r['height']/ppu*Z[1])
    if d['m_DrawMode']!=0: sw,sh=abs(d['m_Size']['x']*Z[0]),abs(d['m_Size']['y']*Z[1])
    x0=P[0]-pv['x']*sw if Z[0]>=0 else P[0]-(1-pv['x'])*sw; y0=P[1]-pv['y']*sh if Z[1]>=0 else P[1]-(1-pv['y'])*sh
    ix=max(0,min(x0+sw,cx+hw)-max(x0,cx-hw)); iy=max(0,min(y0+sh,cy+h)-max(y0,cy-h)); a=ix*iy/(4*h*hw)
    if a<=0: off+=1; continue
    tot+=a; n+=1; big+=a>=.9
print(f'[{i}] ortho {h:.2f}: visible sprites {n}, off-screen {off}, transparent {hid}; coverage {tot:.1f} screens, of which near-full-screen layers {big}')
