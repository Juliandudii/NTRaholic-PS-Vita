# refs.py <level file> <class name> <n references to list> : objects of a scene with a script of that class, and the objects its fields point at, in order
import UnityPy,os,struct,sys
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip(); lev,cls=sys.argv[1:3]
env=UnityPy.load(os.path.join(G,lev)); names={}
g2=UnityPy.load(os.path.join(G,'globalgamemanagers.assets'))
for o in g2.objects:
    if o.type.name=='MonoScript':
        d=o.read_typetree(); names[o.path_id]=d['m_ClassName']
gos={};tr={};comp={};mb=[]
for o in env.objects:
    if o.type.name=='GameObject':
        d=o.read_typetree(); gos[o.path_id]=d
        for c in d['m_Component']: comp[c['component']['m_PathID']]=o.path_id
    elif o.type.name in('Transform','RectTransform'): tr[o.path_id]=o.read_typetree()
    elif o.type.name=='MonoBehaviour': mb.append(o)
def path(go):
    t=next((c['component']['m_PathID'] for c in gos[go]['m_Component'] if c['component']['m_PathID'] in tr),0); p=[]
    while t: g=tr[t]['m_GameObject']['m_PathID']; p.append(gos[g]['m_Name']); t=tr[t]['m_Father']['m_PathID']
    return '/'.join(reversed(p))
def name(pid): return names.get(pid,'?')
def refs(o):
    r=o.get_raw_data(); p=12+4+12; n,=struct.unpack_from('<i',r,p); p+=4+((n+3)&~3); out=[]
    while p<=len(r)-4:
        if p<=len(r)-12:
            f,i=struct.unpack_from('<iq',r,p)
            if f==0 and i in gos: out.append((p,'object',i,i)); p+=12; continue
            if f==0 and i in comp: out.append((p,'part of',i,comp[i])); p+=12; continue
        p+=4
    return out
if __name__=='__main__':
    for o in mb:
        r=o.get_raw_data(); own=struct.unpack_from('<iq',r,0)[1]; sc=struct.unpack_from('<iq',r,16)[1]
        if name(sc)==cls:
            print('==',path(own),gos[own]['m_IsActive'],len(r))
            for p,k,i,g in refs(o): print('  @%d %s %d %s %s'%(p,k,i,path(g),gos[g]['m_IsActive']))
        elif len(sys.argv)>3 and int(sys.argv[3]) in [g for _,_,_,g in refs(o)]: print('-- also from',name(sc),'on',path(own),gos[own]['m_IsActive'],[p for p,_,_,g in refs(o) if g==int(sys.argv[3])])
