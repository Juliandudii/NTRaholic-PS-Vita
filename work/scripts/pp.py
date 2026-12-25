import sys,os,collections,UnityPy,json
G=sys.argv[1]; env=UnityPy.load(G+'/globalgamemanagers.assets',*[G+'/level%d'%i for i in range(8)],*[G+'/sharedassets%d.assets'%i for i in range(8)],G+'/resources.assets')
def nm(o):
    try: s=o.m_Script.read(); return s.m_ClassName
    except Exception as e: return None
for name,sf in env.files.items():
    if not hasattr(sf,'objects'): continue
    for o in sf.objects.values():
        if o.type.name!='MonoBehaviour': continue
        try: m=o.read(check_read=False); s=m.m_Script.read(); cn=s.m_ClassName; ns=s.m_Namespace
        except Exception as e: continue
        if 'PostProcessing' in ns: 
            r=o.get_raw_data(); go=None
            try: go=m.m_GameObject.read().m_Name if m.m_GameObject.path_id else None
            except Exception: pass
            print(os.path.basename(name),o.path_id,cn,'en',m.m_Enabled,'go',go,'name',getattr(m,'m_Name',None),len(r),r[28:28+140].hex() if cn in('PostProcessVolume',) else '')
