import sys,os,struct,json,UnityPy
G,S=sys.argv[1:3]; ms=json.load(open(S+'/monoscripts.json')); f='level7'
env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
b=open([os.path.join(S,'moc3',x) for x in os.listdir(S+'/moc3') if x.startswith('38940')][0],'rb').read(); o=struct.unpack_from('<101I',b,0x40); M=struct.unpack_from('<23i',b,o[0])[4]
uvo=struct.unpack_from(f'<{M}i',b,o[44]); vn=struct.unpack_from(f'<{M}i',b,o[43])
tr={};kids={};comp={}
for o_ in sf.objects.values():
    n=o_.type.name
    if n in('Transform','RectTransform'): t=o_.read_typetree(); tr[o_.path_id]=(t['m_GameObject']['m_PathID'],t['m_Father']['m_PathID'])
    elif n=='MeshFilter': t=o_.read_typetree(); comp.setdefault(t['m_GameObject']['m_PathID'],{})['mesh']=t['m_Mesh']['m_PathID']
    elif n=='MonoBehaviour':
        raw=o_.get_raw_data(); k=ms.get(str(struct.unpack_from('<iq',raw,16)[1]),['','','?'])[2]
        if k=='CubismDrawable': comp.setdefault(struct.unpack_from('<iq',raw,0)[1],{})['idx']=struct.unpack_from('<i',raw,32)[0]
        if k=='CubismModel': comp.setdefault(struct.unpack_from('<iq',raw,0)[1],{})['moc']=struct.unpack_from('<iq',raw,32)[1]
g2t={v[0]:k for k,v in tr.items()}; same=flip=0
for g,c in comp.items():
    if 'idx' not in c or 'mesh' not in c: continue
    root=tr[tr[tr[g2t[g]][1]][1]][0]
    if comp.get(root,{}).get('moc')!=38940: continue
    m=sf.objects[c['mesh']].read_typetree(); vd=m['m_VertexData']; ch=vd['m_Channels'][4]; data=bytes(vd['m_DataSize']); stride=0; off=0; st={}
    for k in vd['m_Channels']:
        if k['dimension']&15: st[k['stream']]=max(st.get(k['stream'],0),k['offset']+(k['dimension']&15)*{0:4,1:2,2:1}[k['format']])
    at=0; so={}
    for s in range(4):
        if s in st: so[s]=at; at+=((st[s]+3)//4*4)*vd['m_VertexCount']; at=(at+15)//16*16
    for i in range(min(6,vd['m_VertexCount'])):
        u=struct.unpack_from('<2f',data,so[ch['stream']]+((st[ch['stream']]+3)//4*4)*i+ch['offset']); r=struct.unpack_from('<2f',b,o[78]+4*(uvo[c['idx']]+2*i))
        same+=abs(u[0]-r[0])+abs(u[1]-r[1])<1e-4; flip+=abs(u[0]-r[0])+abs(u[1]-(1-r[1]))<1e-4
print('same',same,'flipped',flip)
