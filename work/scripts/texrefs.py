# which pictures are used by something other than a sprite (materials, raw images, scripts)
import sys,os,json,UnityPy
S='/tmp/claude-0/s/686048721286/scratchpad/'; G=open(S+'G.txt').read().strip(); n=sys.argv[1]
tx={(t['file'],t['pid']) for t in json.load(open(S+'textures.json'))}
env=UnityPy.load(os.path.join(G,n)); f=[x for p,x in list(env.files.items()) if os.path.basename(p)==n][0]; ext=[os.path.basename(e.path) for e in f.externals]; out={}
def walk(v,who):
    if isinstance(v,dict):
        if 'm_FileID' in v and 'm_PathID' in v and len(v)==2:
            k=(n if v['m_FileID']==0 else ext[v['m_FileID']-1] if 0<v['m_FileID']<=len(ext) else '?',v['m_PathID'])
            if k in tx: out.setdefault(k[0]+':'+str(k[1]),[]).append(who)
        else:
            for x in v.values(): walk(x,who)
    elif isinstance(v,(list,tuple)):
        for x in v: walk(x,who)
import struct
from UnityPy.enums import ClassIDType
for o in f.objects.values():
    if o.type.name=='Material': walk(o.read_typetree(),'Material')
    elif o.type.name=='MonoBehaviour':
        # raw scan: a pointer is a file number (int32) and an object number (int64)
        b=o.get_raw_data()
        for i in range(0,len(b)-11,4):
            a,p=struct.unpack_from('<iq',b,i)
            if 0<=a<=len(ext) and p>0:
                k=(n if a==0 else ext[a-1],p)
                if k in tx: out.setdefault(k[0]+':'+str(k[1]),[]).append('Mono')
json.dump(out,open(S+'v2/ref_'+n+'.json','w')); print(n,len(out))
