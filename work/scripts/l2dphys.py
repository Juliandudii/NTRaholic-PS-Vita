# size of every Live2D physics rig; the parse must consume each object exactly, otherwise it aborts
import sys,os,json,struct,UnityPy
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json')); env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; out=[]
for o in sf.objects.values():
    if o.type.name!='MonoBehaviour': continue
    r=o.get_raw_data(); k=ms.get(str(struct.unpack_from('<iq',r,16)[1]))
    if not k or k[2]!='CubismPhysicsController': continue
    p=28
    def i():
        global p; v=struct.unpack_from('<i',r,p)[0]; p+=4; return v
    def st():
        global p; n=i(); p+=(n+3)&~3
    st(); n=i(); ni=no=np=0
    for _ in range(n):
        a=i(); ni+=a
        for _ in range(a): st(); p+=8+4+4+4+4
        b=i(); no+=b
        for _ in range(b): st(); p+=4+8+4+4+4+4
        c=i(); np+=c; p+=24*c+24
    p+=16; assert p==len(r),(p,len(r)); out.append((n,ni,no,np))
json.dump(out,open(f'{S}/l2dphys_{f}.json','w'))
