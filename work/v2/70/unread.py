import sys,os,glob,collections
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip()
R=[l.rstrip('\n').split('\t') for p in sorted(glob.glob(S+'/v2/70/det/p*.tsv')) for l in open(p)]; bad=[(int(r[0]),int(r[1])) for r in R if len(r)<11]
import UnityPy
c=collections.Counter()
for f in sorted({b[0] for b in bad}):
    env=UnityPy.load(os.path.join(G,convert.FILES[f])); objs={q.path_id:q for q in env.objects}
    for ff,p in bad:
        if ff!=f: continue
        try:
            t=objs[p].read_typetree(); st=t.get('m_StreamData',{}); c[(t['m_Name'][:24],t['m_Width'],t['m_Height'],t['m_TextureFormat'],t['m_CompleteImageSize'],len(t.get('image data',b'')),st.get('size'))]+=1
        except Exception as e: c[('?',str(e)[:60])]+=1
for k,v in c.items(): print(v,k)
