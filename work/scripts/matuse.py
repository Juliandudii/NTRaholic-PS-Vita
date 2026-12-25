import sys,os,json,collections,UnityPy
S='/tmp/claude-0/s/686048721286/scratchpad/'; G=open(S+'G.txt').read().strip(); n=sys.argv[1]
env=UnityPy.load(os.path.join(G,n)); f=[x for p,x in list(env.files.items()) if os.path.basename(p)==n][0]; ext=[os.path.basename(e.path) for e in f.externals]
sh={}; out=[]
for o in f.objects.values():
    if o.type.name=='Shader':
        t=o.read_typetree(); sh[o.path_id]=t['m_ParsedForm']['m_Name']
for o in f.objects.values():
    if o.type.name=='Material':
        t=o.read_typetree(); s=t['m_Shader']; q=t['m_SavedProperties']
        for name,e in q['m_TexEnvs']:
            p=e['m_Texture']
            if p['m_PathID']: out.append([n,o.path_id,s['m_FileID'],s['m_PathID'],sh.get(s['m_PathID']) if s['m_FileID']==0 else (ext[s['m_FileID']-1]+':'+str(s['m_PathID'])),t['m_ShaderKeywords'],name,(n if p['m_FileID']==0 else ext[p['m_FileID']-1]),p['m_PathID'],dict(q['m_Floats']).get('_StraightAlphaInput'),[e['m_Scale']['x'],e['m_Scale']['y'],e['m_Offset']['x'],e['m_Offset']['y']]])
json.dump([out,sh],open(S+'v2/mat_'+n+'.json','w'))
