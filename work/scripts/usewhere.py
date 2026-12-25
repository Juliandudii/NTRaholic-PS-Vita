# every object (scene and prefab) whose Image, SpriteRenderer or script refers to one of the given sprites (path ids in resources.assets), with the raw field offset for scripts
import UnityPy, sys, os
G=sys.argv[1]; want={int(x) for x in sys.argv[2:]}
import struct
names={}
for fn in ['resources.assets']+['level%d'%i for i in range(8)]+['sharedassets%d.assets'%i for i in range(8)]:
    env=UnityPy.load(os.path.join(G,fn)); f=next(iter(env.files.values()))
    ext=[e.path.split('/')[-1] for e in f.externals]
    fid=0 if fn=='resources.assets' else (ext.index('resources.assets')+1 if 'resources.assets' in ext else None)
    if fid is None: print(fn,'no link to resources.assets'); continue
    pats=[struct.pack('<iq',fid,w) for w in want]
    go={}; tr={}
    hits=[]
    for o in f.objects.values():
        t=o.type.name
        if t in('MonoBehaviour','SpriteRenderer','AnimationClip'):
            raw=o.get_raw_data()
            for w,p in zip(want,pats):
                at=raw.find(p)
                while at>=0:
                    hits.append((o,w,at,len(raw))); at=raw.find(p,at+1)
    def path(goid):
        s=[]
        while goid:
            g=f.objects[goid].read(); s.append(g.m_Name+('' if g.m_IsActive else '(off)')); c=g.m_Component[0]; c=getattr(c,'component',c)
            if isinstance(c,tuple): c=c[1]
            tt=f.objects[c.m_PathID].read(); fa=tt.m_Father.m_PathID
            goid=f.objects[fa].read().m_GameObject.m_PathID if fa else 0
        return '/'.join(reversed(s))
    for o,w,at,n in hits:
        raw=o.get_raw_data()
        if o.type.name=='AnimationClip': print(fn,o.type.name,o.path_id,o.read().m_Name,'sprite',w,'at',at); continue
        gid=struct.unpack_from('<q',raw,4)[0]
        sc=''
        if o.type.name=='MonoBehaviour':
            sid=struct.unpack_from('<iq',raw,16)
            sc=str(sid)
            try:
                m=o.read(check_read=False).m_Script.read(); sc=m.m_ClassName
            except Exception as e: pass
        print(fn,o.type.name,o.path_id,sc,'sprite',w,'at',at,'of',n,path(gid))
