import UnityPy, sys
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); lv=sys.argv[1]; want=sys.argv[2:]; env=UnityPy.load(G+'/'+lv,G+'/globalgamemanagers.assets',G+'/resources.assets'); f=[x for n,x in env.files.items() if n.endswith(lv)][0]
for o in f.objects.values():
    if o.type.name!='GameObject': continue
    g=o.read()
    if g.m_Name not in want: continue
    l=[]
    for c in g.m_Component:
        p=c.component
        if p.path_id not in f.objects: l.append('?'); continue
        q=f.objects[p.path_id]; k=q.type.name
        if k=='MonoBehaviour':
            try: k=q.read(check_read=False).m_Script.read().m_ClassName
            except Exception: pass
        l.append(k)
    print(g.m_Name,'on' if g.m_IsActive else 'off',l)
