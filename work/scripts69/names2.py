# names2.py <file index> <pid>...: name, resource path and users of pictures; explicit names are masked
import sys,os,struct,collections,re
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert, UnityPy
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); fi=int(sys.argv[1]); want={int(x) for x in sys.argv[2:]}
F=re.compile('sex|naked|nude|cum|whore|h_|/h/|dick|puss|fuck|penis|blow|creamp|slut|bj|anal|orgas|breast|boob|nipple|semen|onsen|bath|milk|lick|kiss|lilith|devil|hidden|vagina|ass|condom',re.I); nm=lambda s: s if not F.search(s) else '(masked, %d letters)'%len(s)
env=UnityPy.load(*[os.path.join(G,q) for q in convert.FILES]); A={os.path.basename(a.name):a for a in env.assets}
a=A[convert.FILES[fi]]; cont=collections.defaultdict(list)
for o in A['globalgamemanagers'].objects.values():
    if o.type.name=='ResourceManager':
        for k,v in o.read_typetree()['m_Container']: cont[(v['m_FileID'],v['m_PathID'])].append(k)
ext0=[os.path.basename(e.path) for e in A['globalgamemanagers'].externals]
sp=collections.defaultdict(list)
for o in a.objects.values():
    if o.type.name=='Sprite':
        d=o.read(); t=d.m_RD.texture
        if t.m_FileID==0 and t.m_PathID in want: sp[t.m_PathID].append((o.path_id,nm(d.m_Name)))
for p in sys.argv[2:]:
    p=int(p); d=a.objects[p].read(); paths=[nm(k) for (f,q),v in cont.items() for k in v if q==p and f and ext0[f-1]==convert.FILES[fi]]; print(p,nm(d.m_Name),f'{d.m_Width}x{d.m_Height}','format',int(d.m_TextureFormat),'path',paths[:2],'cut-outs',len(sp[p]),sp[p][:3])
