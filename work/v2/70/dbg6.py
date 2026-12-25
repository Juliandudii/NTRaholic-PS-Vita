import sys,os,struct,collections
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert, UnityPy, numpy as np
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip()
w,h,_,px=convert.pixels(G,'resources.assets',358); x,y,cw,ch=74,142,473,693; c=px[y:y+ch,x:x+cw]; j,i=1,4; q=c[ch*j//8:ch*(j+1)//8, cw*i//8:cw*(i+1)//8]; print('block',q.shape,'mean',q.mean((0,1)),'std',q.std((0,1))); print('green of 14 x 20 points'); print(q[30:44,10:30,1]); print('alpha',np.unique(q[...,3])[:10])
env=UnityPy.load(*[os.path.join(G,n) for n in convert.FILES]); want={5572:'6',7089:'5',7537:'2',7470:'7',8472:'4',6229:'n3'}
for a in env.assets:
    name=os.path.basename(a.name)
    if name not in convert.FILES: continue
    ext=[os.path.basename(e.path) for e in a.externals]
    for o in a.objects.values():
        if o.type.name in('SpriteRenderer','MonoBehaviour','AnimationClip'):
            raw=o.get_raw_data()
            for p in want:
                b=struct.pack('<q',p); k=raw.find(b)
                while k>=0:
                    if k>=4:
                        fid=struct.unpack_from('<i',raw,k-4)[0]
                        if (fid==0 and name=='resources.assets') or (0<fid<=len(ext) and ext[fid-1]=='resources.assets'): print('used by',o.type.name,name,o.path_id,'for mobile/'+want[p])
                    k=raw.find(b,k+1)
