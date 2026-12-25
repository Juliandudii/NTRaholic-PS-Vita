# numbers about pictures without showing them: share of transparent, grey, skin-coloured and saturated pixels
import UnityPy,sys,os,re,csv,numpy as np
G=sys.argv[1]; rx=re.compile(sys.argv[2],re.I); out=sys.argv[3] if len(sys.argv)>3 else None
rows=[q for q in csv.reader(open('/tmp/claude-0/s/686048721286/scratchpad/names/tex.csv')) if q[1]=='Texture2D' and rx.fullmatch(q[3])]
env={}
for q in rows:
    f=q[0]
    if f not in env: env[f]={o.path_id:o for o in UnityPy.load(os.path.join(G,f)).objects if o.type.name=='Texture2D'}
    im=env[f][int(q[2])].read().image.convert('RGBA'); a=np.asarray(im).astype(int); A=a[...,3]; v=A>40; n=max(1,v.sum()); r,g,b=a[...,0][v],a[...,1][v],a[...,2][v]; mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b)
    grey=((mx-mn)<16).sum()/n; skin=((r>150)&(g>90)&(b>70)&(r>g+15)&(g>=b-5)&(r-b>25)&(r-b<130)).sum()/n
    print('%-22s %5s %-24s %9s clear %3d%% grey %3d%% skin-like %3d%% mean alpha %3d'%(f,q[2],q[3],q[4]+'x'+q[5],100*(~v).mean(),100*grey,100*skin,A.mean()))
    if out: os.makedirs(out,exist_ok=True); im.save('%s/%s_%s.png'%(out,q[2],q[3]))
