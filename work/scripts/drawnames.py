import sys,os,json,struct,UnityPy
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json'))
env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; out=set()
for o in sf.objects.values():
    if o.type.name=='MonoBehaviour':
        raw=o.get_raw_data()
        if ms.get(str(struct.unpack_from('<iq',raw,16)[1]),['','','?'])[2]=='CubismDrawable':
            g=struct.unpack_from('<iq',raw,0)[1]; out.add(sf.objects[g].read_typetree()['m_Name'])
json.dump(sorted(out),open(f'{S}/drawnames_{f}.json','w')); print(f,len(out))
