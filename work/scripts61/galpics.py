# the pictures of the album's window (level2): name, file, id, size, share of skin-like colours, main colours; and the 28 photos: only sizes
import UnityPy,os,struct,sys
sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61')
import numpy as np
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
env=UnityPy.load(os.path.join(G,'level2')); f=env.file if hasattr(env,'file') else list(env.files.values())[0]
gos={};tr={};mb=[]
for o in env.objects:
    if o.type.name=='GameObject': gos[o.path_id]=o.read_typetree()
    elif o.type.name in('Transform','RectTransform'): tr[o.path_id]=o.read_typetree()
    elif o.type.name=='MonoBehaviour': mb.append(o)
def path(go):
    t=next((c['component']['m_PathID'] for c in gos[go]['m_Component'] if c['component']['m_PathID'] in tr),0); p=[]
    while t: g=tr[t]['m_GameObject']['m_PathID']; p.append(gos[g]['m_Name']); t=tr[t]['m_Father']['m_PathID']
    return '/'.join(reversed(p))
ext=[e.path for e in f.externals]
seen={}
def pics(o):
    r=o.get_raw_data(); out=[]
    for p in range(28,len(r)-11,4):
        fi,i=struct.unpack_from('<iq',r,p)
        if 0<fi<=len(ext) and i>0: out.append((p,ext[fi-1],i))
    return out
A={}
def sprite(fn,i):
    fn=os.path.basename(fn)
    if fn not in A:
        try: A[fn]={o.path_id:o for o in UnityPy.load(os.path.join(G,fn)).objects}
        except Exception as e: A[fn]={}
    o=A[fn].get(i); return o.read() if o is not None and o.type.name=='Sprite' else None
done=set()
for o in mb:
    own=struct.unpack_from('<iq',o.get_raw_data(),0)[1]
    if own not in gos: continue
    p=path(own)
    if '/idle_ui/gallery' not in p: continue
    for at,fn,i in pics(o):
        if (fn,i) in done: continue
        s=sprite(fn,i)
        if s is None: continue
        done.add((fn,i)); im=s.image.convert('RGBA'); a=np.asarray(im).astype(int); m=a[...,3]>128; n=max(1,m.sum()); r,g,b=a[...,0],a[...,1],a[...,2]
        skin=((r>150)&(g>90)&(g<230)&(b>70)&(r>g+12)&(g>b-5)&(r-b>25)&m).sum()/n
        q=(a[m][:, :3]//32*32+16); v,c=np.unique(q,axis=0,return_counts=True); k=np.argsort(-c)[:3]
        print('%-34s %-18s %6d %5dx%-5d solid %.2f skin %.2f  %s   %s'%(s.m_Name[:34],os.path.basename(fn),i,im.width,im.height,m.mean(),skin,' '.join('%02x%02x%02x:%.0f%%'%(*v[j],100*c[j]/n) for j in k),p.split('/gallery',1)[1][:46]))
