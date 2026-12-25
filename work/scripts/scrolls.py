# all Button objects of the given scene files: path, picture, own scripts, text under it
import UnityPy, sys, os, struct
G=sys.argv[1]; 
renv=UnityPy.load(os.path.join(G,'resources.assets')); R=next(iter(renv.files.values()))
for fn in sys.argv[2:]:
    env=UnityPy.load(os.path.join(G,fn)); f=next(iter(env.files.values())); ext=[e.path.split('/')[-1] for e in f.externals]
    memo={}
    def path(goid):
        if goid in memo: return memo[goid]
        g=f.objects[goid].read(); c=g.m_Component[0]; c=getattr(c,'component',c); c=c[1] if isinstance(c,tuple) else c
        fa=f.objects[c.m_PathID].read().m_Father.m_PathID
        s=(path(f.objects[fa].read().m_GameObject.m_PathID)+'/' if fa else '')+g.m_Name+('' if g.m_IsActive else '(off)'); memo[goid]=s; return s
    cls={}
    for o in f.objects.values():
        if o.type.name=='MonoBehaviour':
            try: cls[o.path_id]=o.read(check_read=False).m_Script.read().m_ClassName
            except Exception: cls[o.path_id]='?'
    for pid,cn in cls.items():
        if cn not in ('ScrollRect','Slider','Scrollbar','InputField'): continue
        raw=f.objects[pid].get_raw_data(); gid=struct.unpack_from('<q',raw,4)[0]; g=f.objects[gid].read(); scripts=[]; spr=''
        for c in g.m_Component:
            c=getattr(c,'component',c); c=c[1] if isinstance(c,tuple) else c; k=cls.get(c.m_PathID)
            if k=='Image':
                r2=f.objects[c.m_PathID].get_raw_data(); fid,sp=struct.unpack_from('<iq',r2,88)
                try: spr=(f if fid==0 else R if ext[fid-1]=='resources.assets' else None).objects[sp].read().m_Name if sp else '-'
                except Exception: spr='%d:%d'%(fid,sp)
            elif k and k not in('Button','Text'): scripts.append(k)
        print(fn,'|',cn,'|',path(gid),'|',spr,'|',','.join(scripts))
