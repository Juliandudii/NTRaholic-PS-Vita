import sys,os,UnityPy
G=sys.argv[1]
for f in ['Resources/unity default resources','resources.assets','sharedassets0.assets']:
    p=os.path.join(G,f)
    if not os.path.exists(p): print('missing',f); continue
    env=UnityPy.load(p); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    for o in sf.objects.values():
        if o.type.name=='Font':
            try:
                t=o.read_typetree(); d=t.pop('m_FontData',b''); t.pop('m_CharacterRects',None); t.pop('m_KerningValues',None); print(f,o.path_id,len(d),{k:v for k,v in t.items() if k not in('m_FallbackFonts','m_FontNames')},t.get('m_FontNames'))
            except Exception as e: print(f,o.path_id,'ERR',str(e)[:200])
