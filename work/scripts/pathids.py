import sys,os,json,UnityPy
G,lev=sys.argv[1],sys.argv[2]; want=sys.argv[3].split(',')
env=UnityPy.load(os.path.join(G,lev))
for o in env.objects:
    if o.type.name=='MonoBehaviour':
        try: m=o.read(check_read=False); s=m.m_Script.read(); 
        except Exception as e: continue
        if s.m_ClassName in want: print(s.m_ClassName,o.path_id,'order',s.m_ExecutionOrder,'enabled',m.m_Enabled,'object',m.m_GameObject.read().m_Name,'active',m.m_GameObject.read().m_IsActive)
