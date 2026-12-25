# persistent calls of the buttons whose path matches: target object, method, argument
import UnityPy, sys, os, struct, re
G=sys.argv[1]; fn=sys.argv[2]; rx=re.compile(sys.argv[3])
env=UnityPy.load(os.path.join(G,fn)); f=next(iter(env.files.values())); memo={}
def path(goid):
    if goid in memo: return memo[goid]
    g=f.objects[goid].read(); c=g.m_Component[0]; c=getattr(c,'component',c); c=c[1] if isinstance(c,tuple) else c
    fa=f.objects[c.m_PathID].read().m_Father.m_PathID; s=(path(f.objects[fa].read().m_GameObject.m_PathID)+'/' if fa else '')+g.m_Name; memo[goid]=s; return s
for o in f.objects.values():
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data(); gid=struct.unpack_from('<q',raw,4)[0]
    if gid not in f.objects: continue
    try: p=path(gid)
    except Exception: continue
    if not rx.search(p) or b'UnityEngine.' not in raw: continue
    for m in re.finditer(rb'[A-Za-z_][A-Za-z0-9_.]*, [A-Za-z][A-Za-z0-9_.\-]*',raw):
        q=m.start(); n=struct.unpack_from('<I',raw,q-4)[0]
        if n!=len(m.group(0)) or q<16: continue
        fid,pid=struct.unpack_from('<iq',raw,q-16); e=q+((n+3)&~3); k=struct.unpack_from('<I',raw,e)[0]
        if k>80: continue
        meth=raw[e+4:e+4+k].decode('latin1'); r=e+4+((k+3)&~3); name='?'
        if fid==0 and pid in f.objects:
            t=f.objects[pid]
            try: name=path(pid) if t.type.name=='GameObject' else path(struct.unpack_from('<q',t.get_raw_data(),4)[0])+' <'+t.type.name+'>'
            except Exception: pass
        mode=struct.unpack_from('<i',raw,r)[0]; print(p,'->',name,'.',meth,'mode',mode,'bool arg', raw[-200:].hex()[-0:] if 0 else '', [struct.unpack_from('<i',raw,r+4*j)[0] for j in range(4,12) if r+4*j+4<=len(raw)])
