# default-pose vertices of every Live2D part, as the official importer stored them: model -> drawable index -> positions
import sys,os,struct,json,pickle,UnityPy
from collections import defaultdict
G,S,f,out=sys.argv[1:5]; ms=json.load(open(S+'/monoscripts.json'))
env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
tr={};kids=defaultdict(list);comps=defaultdict(list);script={}
for o in sf.objects.values():
    n=o.type.name
    if n in('Transform','RectTransform'):
        t=o.read_typetree(); tr[o.path_id]=t['m_GameObject']['m_PathID']; kids[t['m_Father']['m_PathID']].append(o.path_id)
    elif n=='MonoBehaviour':
        raw=o.get_raw_data(); script[o.path_id]=ms.get(str(struct.unpack_from('<iq',raw,16)[1]),['','','?'])[2]; comps[struct.unpack_from('<iq',raw,0)[1]].append(o.path_id)
    elif n=='MeshFilter':
        t=o.read_typetree(); comps[t['m_GameObject']['m_PathID']].append(('mf',t['m_Mesh']['m_FileID'],t['m_Mesh']['m_PathID']))
g2t={v:k for k,v in tr.items()}; res=[]
def under(t):
    st=[t]
    while st: x=st.pop(); yield x; st+=kids[x]
for pid,k in list(script.items()):
    if k!='CubismModel': continue
    raw=sf.objects[pid].get_raw_data(); go=struct.unpack_from('<iq',raw,0)[1]
    n,=struct.unpack_from('<I',raw,28); p=32+(n+3)//4*4; mf,mp=struct.unpack_from('<iq',raw,p)
    d={}
    for t in under(g2t[go]):
        g=tr[t]; idx=None; mesh=None
        for c in comps[g]:
            if isinstance(c,tuple): mesh=c[1:]
            elif script[c]=='CubismDrawable':
                r2=sf.objects[c].get_raw_data(); n2,=struct.unpack_from('<I',r2,28); idx,=struct.unpack_from('<i',r2,32+(n2+3)//4*4)
        if idx is not None and mesh and mesh[0]==0 and mesh[1]:
            m=sf.objects[mesh[1]].read_typetree(); vd=m['m_VertexData']; vc=vd['m_VertexCount']; data=bytes(vd['m_DataSize']); ch=vd['m_Channels'][0]; assert ch['format']==0
            stride=0
            for c in vd['m_Channels']:
                if c['stream']==0 and c['dimension']&15: stride=max(stride,c['offset']+(c['dimension']&15)*{0:4,1:2,2:1}[c['format']])
            d[idx]=[struct.unpack_from('<2f',data,i*stride+ch['offset']) for i in range(vc)]
    res.append((f,pid,mf,mp,d))
with open(out,'wb') as w:
    for f_,pid,mf,mp,d in res:
        w.write(struct.pack('<4sqiqI',b'MODL',pid,mf,mp,len(d)))
        for i,v in d.items(): w.write(struct.pack('<iI',i,len(v))); w.write(b''.join(struct.pack('<2f',*q) for q in v))
print(f,len(res),'models',sum(len(r[4]) for r in res),'parts', set((r[2],r[3]) for r in res))
