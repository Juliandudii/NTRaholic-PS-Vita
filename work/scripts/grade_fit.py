import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts')
import numpy as np
from PIL import Image
from grade import grade
im=np.asarray(Image.open(sys.argv[1]).convert('RGB'))/255.; r=np.random.default_rng(1).random((20000,3)); t=np.concatenate([r,im.reshape(-1,3)[::25]]); y=grade(t); W=np.array([.2126729,.7151522,.072175])
def f(p,x):
    a,b,c,s=p; l=x*x*(a+x*(b+x*c)); l=l+s*(l-(l@W)[:,None]); return np.sqrt(np.clip(l,0,1))
p=np.array([1,0,0,.15]); lam=1e-3
def res(p): return (f(p,t)-y).ravel()
e=res(p); 
for it in range(60):
    J=np.stack([(res(p+np.eye(4)[i]*1e-5)-e)/1e-5 for i in range(4)],1); A=J.T@J; st=np.linalg.solve(A+lam*np.diag(np.diag(A)),-J.T@e); n=res(p+st)
    if (n@n)<(e@e): p=p+st; e=n; lam*=.3
    else: lam*=4
d=np.abs(f(p,t)-y).max(1)*255; k=len(r); print('a b c s =',np.round(p,4)); print('random colours: mean %.2f, 99%% below %.1f, most %.1f; picture: mean %.2f, 99%% below %.1f, most %.1f'%(d[:k].mean(),np.percentile(d[:k],99),d[:k].max(),d[k:].mean(),np.percentile(d[k:],99),d[k:].max()))
