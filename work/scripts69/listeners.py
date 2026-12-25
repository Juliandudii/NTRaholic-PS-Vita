# persistent listeners of the buttons a script points to: listeners.py <level> <script class> <field,field,...>
import UnityPy, sys
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); lv,cls,fields=sys.argv[1:4]; env=UnityPy.load(G+'/'+lv,G+'/globalgamemanagers.assets',G+'/resources.assets'); f=[x for n,x in env.files.items() if n.endswith(lv)][0]
def name(o):
    try: return f.objects[o].read(check_read=False).m_Name
    except Exception: return '?'
def desc(pid):
    if pid not in f.objects: return str(pid)
    o=f.objects[pid]; r=o.read(check_read=False)
    if o.type.name=='GameObject': return 'GameObject '+r.m_Name
    g=r.m_GameObject.path_id; k=o.type.name
    if k=='MonoBehaviour':
        try: k=r.m_Script.read().m_ClassName
        except Exception: pass
    return k+' on '+name(g)
import struct
# the classes have no type trees in the player: the listeners are read from the raw bytes of the button (m_OnClick is its last field)
def calls(pid):
    raw=f.objects[pid].get_raw_data(); out=[]
    # look for the array of persistent calls: count, then target (fileID, pathID), typeName string, method string, mode ...
    def rstr(p):
        n=struct.unpack_from('<i',raw,p)[0]
        if n<0 or n>300 or p+4+n>len(raw): return None,p
        s=raw[p+4:p+4+n]; q=p+4+n; q=(q+3)&~3; return s.decode('utf8','replace'),q
    i=0
    while i+12<len(raw):
        fid,pp=struct.unpack_from('<iq',raw,i)
        if fid in(0,1,2,3) and pp in f.objects and fid==0:
            for typed in(True,False):
                p=i+12
                if typed:
                    t,p=rstr(p)
                    if t is None or ',' not in t: continue
                m,p2=rstr(p)
                if m and m.replace('_','').replace('.','').isalnum() and len(m)>2 and p2+4<=len(raw):
                    mode=struct.unpack_from('<i',raw,p2)[0]
                    if 0<=mode<=6:
                        ofid,opp,=struct.unpack_from('<iq',raw,p2+4); tn,q=rstr(p2+16); iv,fv=struct.unpack_from('<if',raw,q); sv,q=rstr(q+8); bv=raw[q] if q<len(raw) else -1
                        out.append('%s.%s mode %d int %d str %s bool %d'%(desc(pp),m,mode,iv,sv,bv)); i=q-1; break
        i+=4
    return out
for o in f.objects.values():
    if o.type.name!='MonoBehaviour': continue
    try: r=o.read(check_read=False); c=r.m_Script.read().m_ClassName
    except Exception: continue
    if c!=cls: continue
    print('script on',name(r.m_GameObject.path_id)); raw=o.get_raw_data(); n=0
    for i in range(0,len(raw)-11,4):
        fid,pp=struct.unpack_from('<iq',raw,i)
        if fid==0 and pp in f.objects and f.objects[pp].type.name=='MonoBehaviour':
            d=desc(pp)
            if d.startswith('Button '): print('  ',d); [print('       ->',x) for x in calls(pp)]
