# geometry of every sprite: polygon in picture pixels, area share, atlas flags -> geom_<file>.json
import sys,os,json,struct,UnityPy,numpy as np
S='/tmp/claude-0/s/686048721286/scratchpad/'; G=open(S+'G.txt').read().strip(); n=sys.argv[1]; out=[]
env=UnityPy.load(os.path.join(G,n)); f=[x for p,x in list(env.files.items()) if os.path.basename(p)==n][0]; ext=[os.path.basename(e.path) for e in f.externals]
for o in f.objects.values():
    if o.type.name!='Sprite': continue
    t=o.read_typetree(); rd=t['m_RD']; p=rd['texture']; vd=rd['m_VertexData']; nv=vd['m_VertexCount']; ch=vd['m_Channels'][0]; data=bytes(vd['m_DataSize']); 
    streams={}
    for c in vd['m_Channels']:
        if c['dimension']&15: streams[c['stream']]=max(streams.get(c['stream'],0),c['offset']+(c['dimension']&15)*4)
    st=(streams[0]+3)//4*4; pos=np.array([struct.unpack_from('<ff',data,i*st+ch['offset']) for i in range(nv)],np.float64); ix=np.frombuffer(bytes(rd['m_IndexBuffer']),np.uint16)
    uvt=rd['uvTransform']; tr=rd['textureRect']; r=t['m_Rect']
    x=pos[:,0]*uvt['x']+uvt['y']; y=pos[:,1]*uvt['z']+uvt['w']; tri=ix.reshape(-1,3); a=np.abs((x[tri[:,1]]-x[tri[:,0]])*(y[tri[:,2]]-y[tri[:,0]])-(y[tri[:,1]]-y[tri[:,0]])*(x[tri[:,2]]-x[tri[:,0]])).sum()/2
    out.append(dict(file=n,pid=o.path_id,tf=(n if p['m_FileID']==0 else ext[p['m_FileID']-1]),tp=p['m_PathID'],ppu=t['m_PixelsToUnits'],box=[float(x.min()),float(y.min()),float(x.max()),float(y.max())],area=float(a),nv=nv,ni=len(ix),raw=rd['settingsRaw'],trect=[tr['x'],tr['y'],tr['width'],tr['height']],rect=[r['x'],r['y'],r['width'],r['height']],x=[round(float(v),3) for v in x],y=[round(float(v),3) for v in y],ix=[int(v) for v in ix]))
json.dump(out,open(S+'v2/geom_'+n+'.json','w')); print(n,len(out))
