# refs.py <game data> <file> <object path regex>: sprites and textures that the components of matching objects point to
import UnityPy,sys,os,re,struct,csv
G,f,rx=sys.argv[1],sys.argv[2],re.compile(sys.argv[3]); a=[x for x in UnityPy.load(os.path.join(G,f)).files.values() if hasattr(x,'objects')][0]; ext=[f]+[x.path.split('/')[-1] for x in a.externals]
tex={(q[0],int(q[2])):q for q in csv.reader(open('/tmp/claude-0/s/686048721286/scratchpad/names/tex.csv'))}
go={};tr={}
for o in a.objects.values():
    if o.type.name=='GameObject': go[o.path_id]=o.read().m_Name
    elif o.type.name in('Transform','RectTransform'): d=o.read(); tr[d.m_GameObject.path_id]=(o.path_id,d.m_Father.path_id)
t2g={v[0]:k for k,v in tr.items()}
def path(g):
    p=[]
    while g in go: p.append(go[g]); g=t2g.get(tr.get(g,(0,0))[1],0)
    return '/'.join(reversed(p))
for o in a.objects.values():
    if o.type.name not in('MonoBehaviour','SpriteRenderer'): continue
    raw=o.get_raw_data(); g=struct.unpack_from('<iq',raw,0)[1]; p=path(g)
    if not rx.search(p): continue
    h=[]
    for off in range(0,len(raw)-11,4):
        fi,pi=struct.unpack_from('<iq',raw,off)
        if 0<=fi<len(ext) and (ext[fi],pi) in tex:
            q=tex[(ext[fi],pi)]; h.append('%s %s:%s %sx%s->tex %s'%(q[1][0],q[2],q[3],q[4],q[5],q[6]))
    if h: print(p[-90:],'|',o.type.name,o.path_id,'|',h)
