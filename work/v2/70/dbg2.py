import sys,os,struct,collections
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert, UnityPy
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); t=convert.sizes()
F='sex|naked|nude|cum|whore|h_|dick|puss|fuck|penis|blow|creamp|slut|bj|anal|orgas'.split('|')
def nm(s): return s if not any(w in s.lower() for w in F) else '(explicit name, %d letters)'%len(s)
env=UnityPy.load(*[os.path.join(G,q) for q in convert.FILES]); want={5660,6002,6011,7174,8276}
for p in (452,815,2034,825,3182): print('table',p,t.get((2,p)))
ggm=[a for a in env.assets if os.path.basename(a.name)=='globalgamemanagers'][0]; cont=collections.defaultdict(list)
for o in ggm.objects.values():
    if o.type.name=='ResourceManager':
        d=o.read_typetree(); 
        for k,v in d['m_Container']: 
            if v['m_PathID'] in want|{452,815,2034,825,3182}: cont[v['m_PathID']].append(k)
print('resource paths',{k:[nm(x) for x in v] for k,v in cont.items()})
for a in env.assets:
    name=os.path.basename(a.name)
    if name not in convert.FILES: continue
    ext=[os.path.basename(e.path) for e in a.externals]
    for o in a.objects.values():
        if name=='resources.assets' and o.path_id in want: d=o.read(); print('sprite',o.path_id,nm(d.m_Name),'rect',d.m_Rect.width,d.m_Rect.height)
        raw=o.get_raw_data()
        if o.type.name in('SpriteRenderer','MonoBehaviour','AnimationClip'):
            for w in want:
                b=struct.pack('<q',w); i=raw.find(b)
                while i>=0:
                    if i>=4:
                        fid=struct.unpack_from('<i',raw,i-4)[0]
                        if (fid==0 and name=='resources.assets') or (0<fid<=len(ext) and ext[fid-1]=='resources.assets'): print('used by',o.type.name,name,o.path_id,'for',w)
                    i=raw.find(b,i+1)
