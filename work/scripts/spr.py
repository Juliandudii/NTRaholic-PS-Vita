# which pictures the images of a scene use: spr.py <game data> <level file> <path regex>
import UnityPy, sys, os, struct, re
G=sys.argv[1]; fn=sys.argv[2]; rx=re.compile(sys.argv[3])
env=UnityPy.load(os.path.join(G,fn)); f=next(iter(env.files.values())); memo={}; ext=[e.path.split('/')[-1] for e in f.externals]; other={}
def file(n):
    if n not in other:
        p=os.path.join(G,n); other[n]=next(iter(UnityPy.load(p).files.values())) if os.path.exists(p) else None
    return other[n]
def path(goid):
    if goid in memo: return memo[goid]
    g=f.objects[goid].read(); c=g.m_Component[0]; c=getattr(c,'component',c); c=c[1] if isinstance(c,tuple) else c
    fa=f.objects[c.m_PathID].read().m_Father.m_PathID; s=(path(f.objects[fa].read().m_GameObject.m_PathID)+'/' if fa else '')+g.m_Name; memo[goid]=s; return s
seen=set()
for o in f.objects.values():
    if o.type.name not in('MonoBehaviour','SpriteRenderer'): continue
    raw=o.get_raw_data(); gid=struct.unpack_from('<q',raw,4)[0]
    if gid not in f.objects: continue
    try: p=path(gid)
    except Exception: continue
    if not rx.search(p): continue
    for at in range(12,len(raw)-11,4):
        fid,pid=struct.unpack_from('<iq',raw,at)
        if not pid or fid<0 or fid>len(ext): continue
        g=f if fid==0 else file(ext[fid-1]); n=fn if fid==0 else ext[fid-1]
        if g is None or pid not in g.objects or g.objects[pid].type.name!='Sprite': continue
        s=g.objects[pid].read(); t=s.m_RD.texture; tn=n if t.m_FileID==0 else [e.path.split('/')[-1] for e in g.externals][t.m_FileID-1]; r=s.m_Rect; k=(p,pid)
        if k in seen: continue
        seen.add(k); print(f'{p}\t{s.m_Name}\tsprite {n}:{pid}\ttexture {tn}:{t.m_PathID}\t{r.width:.0f}x{r.height:.0f}')
