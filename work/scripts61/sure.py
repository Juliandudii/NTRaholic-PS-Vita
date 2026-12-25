"""sure.py "<scene> <kind> <name>" <every> <max> <A build:port folder:data> <B ...>: a story with two programs, compared by numbers. What differs is run again, up to four times; a picture only counts as different if no run of A shows the same as any run of B. A and B may name variables as well: build:port:data:MASKS=4"""
import sys, os, glob, shutil, subprocess, tempfile, numpy as np
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad'; what,every,last,A,B=sys.argv[1:6]; sc,kind,name=what.split(); every,last=int(every),int(last); d=tempfile.mkdtemp(prefix='sr.',dir=S+'/v2/62')
extra=os.environ.get('HIDE','').split(';') if os.environ.get('HIDE') else []
if kind=='file':
    script=open(name).read().rstrip('\n')+'\n'; last=max(int(l.split()[0]) for l in script.splitlines() if l.strip())+10
else:
    script='20 load 2\n'+('300 scene %s\n'%sc if sc!='2' else '')+'450 bot speed %s\n460 bot %s %s\n'%(os.environ.get('SPEED','20'),kind,name)+''.join(e+'\n' for e in extra)+''.join('%d shot s%d\n'%(i,i) for i in range(int(os.environ.get('FROM','480')),last,every))
open(d+'/t','w').write(script)
def start(tag,spec):
    b,port,data=spec.split(':')[:3]; more=dict(x.split('=') for x in spec.split(':')[3:]); sv=d+'/sv_'+tag; shutil.copytree(os.environ.get('SV',S+'/sv_A'),sv); os.mkdir(d+'/'+tag); env=dict(os.environ,AREA='111',GAME_FAST='1',CLOCK='1766430000',GAME_SEED='5',**more)
    if kind!='file': env['BOT_QUIT']='1'
    if os.environ.get('KEEP_PLAIN')!='1': env.pop('PLAIN',None)
    return subprocess.Popen([S+'/'+b+'/ntraholic',S+'/'+data,'--shots',d+'/'+tag,'--save',sv,'--scene','0','--frames',str(last),'--script',d+'/t'],cwd=port,env=env,stdout=open(d+'/'+tag+'.log','w'),stderr=subprocess.STDOUT)
load=lambda f: np.asarray(Image.open(f).convert('RGB')).astype(int)
bad=None; best={}; runs=0
for r in range(int(os.environ.get('ROUNDS','4'))):
    p=[start('a%d'%r,A),start('b%d'%r,B)]; [q.wait() for q in p]; runs+=1; fa=sorted(os.path.basename(f) for f in glob.glob(d+'/a%d/*.png'%r)); fb=set(os.path.basename(f) for f in glob.glob(d+'/b%d/*.png'%r))
    if bad is None: names=fa; bad=set(fa)|fb
    for f in sorted(bad):
        for i in range(r+1):
            for j in range(r+1):
                if r not in (i,j) or f not in bad: continue
                x,y=d+'/a%d/'%i+f,d+'/b%d/'%j+f
                if not os.path.exists(x) or not os.path.exists(y): best.setdefault(f,(999,0,'missing')); continue
                X,Y=load(x),load(y)
                if X.shape!=Y.shape: best[f]=(998,0,'size'); continue
                e=np.abs(X-Y).max(2); m=int(e.max()); 
                if m>2: ys,xs=np.where(e>2); t=(m,len(xs),'x %d-%d y %d-%d'%(xs.min(),xs.max(),ys.min(),ys.max()))
                else: t=(m,0,'')
                if f not in best or t<best[f]: best[f]=t
                if m<=2: bad.discard(f)
    if not bad: break
for f in sorted(bad): print('   ',name.split('/')[-1],f[:-4],'largest %d, %d pixels over 2, %s'%best[f])
print('%-34s %d pictures, %d the same, %d within 2 of 255, %d different (%d rounds)'%(name.split('/')[-1],len(names),sum(v[0]==0 for v in best.values()),sum(0<v[0]<=2 for v in best.values()),len(bad),runs))
shutil.rmtree(d)
