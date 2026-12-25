# Per-texture facts needed for Vita conversion: opaque?, 1-bit alpha?, colour count, transparent share; plus DXT quality on a sample. Numbers only, no images saved.
import sys,os,json,math,numpy as np,UnityPy,etcpak,lz4.block,time
import texture2ddecoder as td
G,S,w,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
T=json.load(open(S+'/textures.json')); T=[t for i,t in enumerate(sorted(T,key=lambda r:-r['bytes'])) if i%n==w]
byf={}
for t in T: byf.setdefault(t['file'],[]).append(t)
out=open(f'{S}/texstat_{w}.jsonl','w'); mm={}
def pot(v): return max(4,min(2048,2**round(math.log2(max(v,1)))))
def box(a,W,H): # area-average resample to W x H on premultiplied floats
    h,w_=a.shape[:2]
    ys=np.linspace(0,h,H+1); xs=np.linspace(0,w_,W+1)
    c=np.zeros((h+1,w_+1,4),np.float32 if h*w_<4e6 else np.float64); c[1:,1:]=a; np.cumsum(c,0,out=c); np.cumsum(c,1,out=c)
    def samp(c,p,ax):
        i=np.minimum(p.astype(int),c.shape[ax]-2); f=(p-i).astype(c.dtype); A=np.take(c,i,ax); B=np.take(c,i+1,ax)
        s=[1]*3; s[ax]=-1; return A+(B-A)*f.reshape(s)
    q=samp(samp(c,ys,0),xs,1); d=np.diff(np.diff(q,axis=0),axis=1); return d/((h/H)*(w_/W))
for f,L in byf.items():
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    for t in L:
        o=sf.objects[t['pid']]; d=o.read_typetree(); sd=d['m_StreamData']; W,H=t['w'],t['h']
        if sd['path']:
            p=os.path.join(G,os.path.basename(sd['path']))
            if p not in mm: mm[p]=np.memmap(p,np.uint8,'r')
            raw=mm[p][sd['offset']:sd['offset']+sd['size']]
        else: raw=np.frombuffer(bytes(d['image data']),np.uint8)
        r=dict(file=f,pid=t['pid'],fmt=t['fmt'],w=W,h=H,filt=t['filt'])
        try:
            fm=t['fmt']
            if fm=='RGBA32': a=np.asarray(raw[:W*H*4]).reshape(H,W,4)
            elif fm=='RGB24': a=np.dstack([np.asarray(raw[:W*H*3]).reshape(H,W,3),np.full((H,W),255,np.uint8)])
            elif fm in('DXT1','DXT5','BC7'):
                b=bytes(raw[:max(1,(W+3)//4)*max(1,(H+3)//4)*(8 if fm=='DXT1' else 16)])
                x={'DXT1':td.decode_bc1,'DXT5':td.decode_bc3,'BC7':td.decode_bc7}[fm](b,W,H); a=np.frombuffer(x,np.uint8).reshape(H,W,4)[:,:,[2,1,0,3]]
            elif fm=='Alpha8': r['alpha8']=True; out.write(json.dumps(r)+'\n'); continue
            else: r['skip']=fm; out.write(json.dumps(r)+'\n'); continue
            
            if W==0 or H==0: r['zero']=True; out.write(json.dumps(r)+'\n'); continue
            al=a[:,:,3]; r['opaque']=bool(al.min()==255); r['bin']=bool(((al==0)|(al==255)).all()); r['clear']=round(float((al==0).mean()),3)
            if al.max()==0: r['empty']=True
            u=np.ascontiguousarray(a).view(np.uint32).ravel(); s=u if u.size<4_000_000 else u[::7]
            r['colours']=int(min(np.unique(s).size,70000))
            if t['filt']!=0 and W*H>=4096 and (hash((f,t['pid']))%9==0 or W*H>12e6):
                tw,th=(pot(W/2),pot(H/2)) if max(W,H)<=4096 else (pot(W/4),pot(H/4))
                if W*H>12e6:
                    n2=4 if max(W,H)>4096 else 2; hh,ww=H//n2*n2,W//n2*n2; x=np.zeros((hh//n2,ww//n2,4),np.float32)
                    for yy in range(n2):
                        for xx in range(n2):
                            q=a[yy:hh:n2,xx:ww:n2].astype(np.float32); q[:,:,:3]*=q[:,:,3:4]/255; x+=q
                    x/=n2*n2
                else:
                    x=a.astype(np.float32); x[:,:,:3]*=x[:,:,3:4]/255
                y=box(x,tw,th); yA=np.clip(y[:,:,3:4],0,255); str_=np.where(yA>0.5,y[:,:,:3]*255/np.maximum(yA,0.5),0)
                im=np.clip(np.concatenate([str_,yA],2)+0.5,0,255).astype(np.uint8)
                op=r['opaque']; cb=(etcpak.compress_bc1 if op else etcpak.compress_bc3)(im.tobytes(),tw,th)
                dec=np.frombuffer((td.decode_bc1 if op else td.decode_bc3)(cb,tw,th),np.uint8).reshape(th,tw,4)[:,:,[2,1,0,3]].astype(np.float32)
                g=im.astype(np.float32); pa=lambda z:np.concatenate([z[:,:,:3]*z[:,:,3:4]/255,z[:,:,3:4]],2)
                e=(pa(g)-pa(dec)); vis=g[:,:,3]>0; mse=float((e[vis][:,:3]**2).mean()) if vis.any() else 0
                r['tw'],r['th']=tw,th; r['psnr']=round(10*math.log10(255**2/max(mse,1e-6)),1); r['dxt']=len(cb); r['lz4']=len(lz4.block.compress(cb,mode='high_compression',compression=9,store_size=False))
        except Exception as e: r['err']=repr(e)[:120]
        out.write(json.dumps(r)+'\n'); a=x=y=u=s=None
out.close(); print('worker',w,'done')
