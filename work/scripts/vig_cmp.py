import sys,os,json,struct,numpy as np,UnityPy
from PIL import Image
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S,fn,prof,a,b=sys.argv[1:7]; ms=json.load(open(S+'/monoscripts.json')); gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
env=UnityPy.load(os.path.join(G,fn)); env.typetree_generator=gen; sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
p=sf.objects[int(prof)].read_typetree(); v=None
for r in p['settings']:
    o=sf.objects[r['m_PathID']]; d=o.read_typetree()
    if ms[str(struct.unpack_from('<iq',o.get_raw_data(),16)[1])][2]=='Vignette': v=d
g=lambda n,df: v[n]['value'] if v[n]['overrideState'] else df
print({k:(x['overrideState'],x['value']) for k,x in v.items() if isinstance(x,dict) and 'overrideState' in x and k!='mask'})
A=np.asarray(Image.open(a).convert('RGB')).astype(float); B=np.asarray(Image.open(b).convert('RGB')).astype(float); H,W=A.shape[:2]; y0=(H-W*9/16)/2; h=W*9/16
yy,xx=np.mgrid[0:H,0:W]; u=(xx+.5)/W; w=1-(yy+.5-y0)/h; I=g('intensity',0); c=g('center',{'x':.5,'y':.5}); col=g('color',{'r':0,'g':0,'b':0}); ro=g('roundness',1); r2=(1-ro)*6+ro
dx=np.abs(u-c['x'])*I*3*(16/9 if g('rounded',0) else 1); dy=np.abs(w-c['y'])*I*3; dx=np.clip(dx,0,1)**r2; dy=np.clip(dy,0,1)**r2; f=np.clip(1-dx*dx-dy*dy,0,1)**(max(.01,g('smoothness',.2)*5))
def s2l(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def l2s(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
K=np.stack([col['r']+(1-col['r'])*f,col['g']+(1-col['g'])*f,col['b']+(1-col['b'])*f],-1); E=l2s(s2l(A/255)*K)*255
m=(np.abs(A-B).max(2)>1); d=np.abs(E-B).max(2)[m]; print('changed pixels %.0f %%; against the exact formula: mean %.2f, 95%% below %.1f, 99%% below %.1f, most %.1f; the effect itself changes them by %.1f on average'%(m.mean()*100,d.mean(),np.percentile(d,95),np.percentile(d,99),d.max(),np.abs(A-B).max(2)[m].mean()))
