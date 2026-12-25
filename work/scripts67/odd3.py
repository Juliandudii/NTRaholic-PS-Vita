import glob, os, re, sys, collections, json
tot=collections.Counter(); files=collections.defaultdict(set)
def walk(o,f):
    if isinstance(o,str):
        if o.startswith('^'):
            for c in o[1:]:
                if ord(c)<32 or 126<ord(c)<0xa1 or 0x2000<=ord(c)<=0x200f or 0x2028<=ord(c)<=0x202f or ord(c) in (0xad,0xfeff,0x3000): tot[ord(c)]+=1; files[ord(c)].add(f)
    elif isinstance(o,list):
        for x in o: walk(x,f)
    elif isinstance(o,dict):
        for x in o.values(): walk(x,f)
for f in sorted(glob.glob(sys.argv[1]+'/*')):
    try: t=open(f,encoding='utf-8-sig').read()
    except Exception: continue
    if '"inkVersion"' not in t[:200]: continue
    walk(json.loads(t),os.path.basename(f))
for c,n in tot.most_common(): print('U+%04X x%d in %d stories, for example %s'%(c,n,len(files[c]),' '.join(sorted(files[c])[:4])))
