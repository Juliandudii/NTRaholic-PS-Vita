# Every link in the documents must have come back from a tool earlier in this session (nothing typed from memory).
import sys,re,json,glob
seen=set()
for line in open(sys.argv[1],encoding='utf-8',errors='replace'):
    try: d=json.loads(line)
    except Exception: continue
    c=d.get('message',{}).get('content')
    if isinstance(c,list):
        for b in c:
            if b.get('type')=='tool_result':
                s=json.dumps(b.get('content'),ensure_ascii=False)
                seen|={u.rstrip('/').rstrip('.,;') for u in re.findall(r'https?://[^\s"\\)<>\]]+',s)}
bad=0
for f in sorted(glob.glob(sys.argv[2]+'/*.md')):
    for u in sorted(set(re.findall(r'\]\((https?://[^)]+)\)',open(f,encoding='utf-8').read()))):
        ok=u.rstrip('/') in seen; bad+=not ok
        if not ok: print('NOT SEEN',f.split('/')[-1],u)
    for p in sorted(set(re.findall(r'`((?:data|tools)/[\w./]+)`',open(f,encoding='utf-8').read()))):
        import os
        if p.startswith('data/') and not os.path.exists(sys.argv[2]+'/'+p): print('MISSING FILE',f.split('/')[-1],p); bad+=1
print('problems',bad,'links known',len(seen))
