# which objects show a sprite of the given textures: spruse.py <game data> <names regex> -> scene, object path, component, active, sprite
import UnityPy,sys,os,re,struct
from concurrent.futures import ProcessPoolExecutor
G=sys.argv[1]; rx=re.compile(sys.argv[2],re.I)
def one(f):
    e=UnityPy.load(os.path.join(G,f)); r=[]
    names=[f]+['resources.assets','sharedassets0.assets','sharedassets1.assets','sharedassets2.assets','sharedassets3.assets','sharedassets4.assets','sharedassets5.assets','sharedassets6.assets','sharedassets7.assets']
    sf=[a for a in e.files.values() if hasattr(a,'objects')] or list(e.files.values()); a=sf[0]; ext=[f]+[x.path.split('/')[-1] for x in a.externals]
    want={}
    import csv
    for q in csv.reader(open('/tmp/claude-0/s/686048721286/scratchpad/names/tex.csv')):
        if rx.fullmatch(q[3]) : want[(q[0],int(q[2]))]=(q[1],q[3],q[4]+'x'+q[5])
    gos={}; trs={}
    for o in a.objects.values():
        if o.type.name=='GameObject': d=o.read(); gos[o.path_id]=(d.m_Name,d.m_IsActive)
        elif o.type.name in('Transform','RectTransform'): d=o.read(); trs[d.m_GameObject.path_id]=(o.path_id,d.m_Father.path_id)
    t2g={v[0]:k for k,v in trs.items()}
    def path(g):
        p=[]; on=True
        while g in gos: p.append(gos[g][0]+('' if gos[g][1] else '(off)')); on=on and gos[g][1]; g=t2g.get(trs.get(g,(0,0))[1],0)
        return '/'.join(reversed(p)),on
    for o in a.objects.values():
        t=o.type.name
        if t not in('SpriteRenderer','MonoBehaviour','AnimationClip','Material'): continue
        raw=o.get_raw_data(); hits=set()
        for off in range(0,len(raw)-11,4):
            fi,pi=struct.unpack_from('<iq',raw,off)
            if 0<=fi<len(ext) and pi>0:
                w=want.get((ext[fi],pi))
                if w: hits.add(w)
        if hits:
            g=struct.unpack_from('<iq',raw,0)[1] if t in('SpriteRenderer','MonoBehaviour') else 0; p,on=path(g); r.append((f,t,o.path_id,'on' if on else 'off',p[-150:],', '.join(sorted('%s:%s %s'%h for h in hits))[:200]))
    return r
if __name__=='__main__':
    fs=['level%d'%i for i in range(8)]+['resources.assets']+['sharedassets%d.assets'%i for i in range(8)]
    with ProcessPoolExecutor(4) as p:
        for l in p.map(one,fs):
            for r in l: print(' | '.join(map(str,r)))
