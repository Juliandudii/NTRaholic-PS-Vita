import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts')
import UnityPy, numpy as np
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
env=UnityPy.load(G+'/resources.assets')
want=int(sys.argv[1])
for o in env.objects:
    if o.path_id==want and o.type.name=='Sprite':
        t=o.read_typetree(); rd=t['m_RD']; vd=rd['m_VertexData']; n=vd['m_VertexCount']; print(t['m_Name'][:3],n,[ (c['stream'],c['offset'],c['format'],c['dimension']) for c in vd['m_Channels'][:5]]); print(rd['uvTransform'],t['m_Rect'],rd['textureRect'])
        d=bytes(vd['m_DataSize']); p=np.frombuffer(d,np.float32)[:n*3].reshape(n,3); u=rd['uvTransform']; uv=np.stack([p[:,0]*u['x']+u['y'],p[:,1]*u['z']+u['w']],1)
        ix=np.frombuffer(bytes(rd['m_IndexBuffer']),np.uint16).reshape(-1,3); 
        A=[ (uv[b]-uv[a])[0]*(uv[c]-uv[a])[1]-(uv[b]-uv[a])[1]*(uv[c]-uv[a])[0] for a,b,c in ix]; print('areas',np.round(sorted(A,key=abs)[:8],3), 'neg',sum(x<0 for x in A),'pos',sum(x>0 for x in A))
        print(np.round(uv,2).tolist()); print(ix.tolist())
