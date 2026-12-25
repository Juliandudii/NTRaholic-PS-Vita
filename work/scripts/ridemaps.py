# the delivery ride's map pieces: where their background pictures lie
import UnityPy, sys, os
env=UnityPy.load(os.path.join(sys.argv[1],'resources.assets')); f=[x for x in env.files.values() if hasattr(x,'objects')][0]
def tr(g):
    c=g.m_Component[0]; c=getattr(c,'component',c); c=c[1] if isinstance(c,tuple) else c; return f.objects[c.m_PathID].read()
def name(t): return f.objects[t.m_GameObject.m_PathID].read().m_Name
for o in f.objects.values():
    if o.type.name!='Transform': continue
    t=o.read()
    if t.m_Father.m_PathID: continue
    kids=[f.objects[k.m_PathID].read() for k in t.m_Children]
    it=[k for k in kids if name(k)=='items']
    if not it: continue
    p=t.m_LocalPosition; q=it[0].m_LocalPosition; out=[]
    for k in it[0].m_Children:
        k=f.objects[k.m_PathID].read(); n=name(k)
        if n.startswith('bg_day') or n.startswith('land'):
            l=k.m_LocalPosition; s=k.m_LocalScale; g=f.objects[k.m_GameObject.m_PathID].read(); out.append('%s%s x %.3f y %.3f s %.4f,%.4f'%(n,'' if g.m_IsActive else '(off)',l.x,l.y,s.x,s.y))
    print(name(t),'items %.3f,%.3f |'%(q.x,q.y),[ '%s %.3f,%.3f'%(name(k),k.m_LocalPosition.x,k.m_LocalPosition.y) for k in kids if name(k)!='items'],'|',' ; '.join(out))
