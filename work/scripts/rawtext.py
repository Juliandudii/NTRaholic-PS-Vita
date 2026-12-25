# static texts in scenes and prefabs (Text / TextMeshPro objects) that contain control words, with their path and whether a Localize sits on the same object
import UnityPy, sys, os, re, struct
G=sys.argv[1]; files=sys.argv[2:]
pat=re.compile(r'(click|mouse|press|keyboard|\bkeys?\b|button|drag|scroll|wheel|\btap|cursor|\bspace\b|steam|patreon|resolution|screen|window|download|\bPC\b|WASD|\besc\b|enter\b|點擊|滑鼠|点击|鼠标|クリック|マウス|클릭|마우스)',re.I)
for fn in files:
    env=UnityPy.load(os.path.join(G,fn)); f=next(iter(env.files.values()))
    def path(goid):
        s=[]
        while goid:
            g=f.objects[goid].read(); s.append(g.m_Name+('' if g.m_IsActive else '(off)')); c=g.m_Component[0]; c=getattr(c,'component',c)
            if isinstance(c,tuple): c=c[1]
            tt=f.objects[c.m_PathID].read(); fa=tt.m_Father.m_PathID
            goid=f.objects[fa].read().m_GameObject.m_PathID if fa else 0
        return '/'.join(reversed(s))
    for o in f.objects.values():
        if o.type.name!='MonoBehaviour': continue
        try: cn=o.read(check_read=False).m_Script.read().m_ClassName
        except Exception: continue
        if cn not in('Text','TextMeshProUGUI','TextMeshPro','I2LocalizedText'): continue
        raw=o.get_raw_data(); best=None
        # the text is the last (Text) or first (TMP) aligned string that is valid utf-8
        i=32
        while i+4<=len(raw):
            n,=struct.unpack_from('<I',raw,i)
            if 2<=n<=4000 and i+4+n<=len(raw):
                try:
                    s=raw[i+4:i+4+n].decode('utf-8')
                    if all(ord(c)>=32 or c in '\n\r\t' for c in s): best=(s,i); 
                    if best and cn!='Text': break
                    if best and best[1]==i: i+=4+(n+3)//4*4; continue
                except UnicodeDecodeError: pass
            i+=4
        if best and pat.search(best[0]):
            gid=struct.unpack_from('<q',raw,4)[0]; g=f.objects[gid].read(); loc=''
            for c in g.m_Component:
                c=getattr(c,'component',c); c=c[1] if isinstance(c,tuple) else c
                co=f.objects[c.m_PathID]
                if co.type.name=='MonoBehaviour':
                    try:
                        if co.read(check_read=False).m_Script.read().m_ClassName=='Localize': loc='Localize'
                    except Exception: pass
            print(fn,o.path_id,cn,loc or '-- no Localize',repr(best[0])[:110],path(gid)[-120:])
