"""maskq.py "<scene> <kind> <name>" <every> <max> <reference> <A> <B> ..: how far each program is from the reference (very fine masks), over all pictures of a story"""
import sys,os,glob,shutil,subprocess,tempfile,numpy as np
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad'; what,ev,last=sys.argv[1:4]; specs=sys.argv[4:]; sc,kind,name=what.split(); ev,last=int(ev),int(last); d=tempfile.mkdtemp(prefix='mq.',dir=S+'/v2/62')
open(d+'/t','w').write('20 load 2\n'+('300 scene %s\n'%sc if sc!='2' else '')+'450 bot speed 20\n460 bot %s %s\n'%(kind,name)+''.join('%d shot s%d\n'%(i,i) for i in range(480,last,ev)))
def start(k,spec):
    b,port,data=spec.split(':')[:3]; more=dict(x.split('=') for x in spec.split(':')[3:]); sv=d+'/sv_%d'%k; shutil.copytree(S+'/sv_A',sv); os.mkdir(d+'/%d'%k); env=dict(os.environ,AREA='111',GAME_FAST='1',CLOCK='1766430000',GAME_SEED='5',BOT_QUIT='1',**more); env.pop('PLAIN',None)
    return subprocess.Popen([S+'/'+b+'/ntraholic',S+'/'+data,'--shots',d+'/%d'%k,'--save',sv,'--scene','0','--frames',str(last),'--script',d+'/t'],cwd=port,env=env,stdout=open(d+'/%d.log'%k,'w'),stderr=subprocess.STDOUT)
p=[start(k,s) for k,s in enumerate(specs)]; [q.wait() for q in p]
L=lambda f: np.asarray(Image.open(f).convert('RGB')).astype(int); fs=sorted(os.path.basename(f) for f in glob.glob(d+'/0/*.png')); out=[]
for k in range(1,len(specs)):
    r=[]
    for f in fs[1:]:
        if not os.path.exists(d+'/%d/'%k+f): continue
        e=np.abs(L(d+'/0/'+f)-L(d+'/%d/'%k+f)).max(2); r.append((e.mean(),(e>8).sum(),(e>24).sum(),e.max()))
    r=np.array(r); r=r[r[:,3]>0] if len(r) else r; out.append('%d pictures: mean %.4f, over 8: %.0f, over 24: %.0f, largest %d'%(len(r),r[:,0].mean(),r[:,1].mean(),r[:,2].mean(),r[:,3].max()) if len(r) else 'all the same')
print(name); [print('   ',s.split(':',3)[0]+' '+(s.split(':',3)+[''])[3],'|',o) for s,o in zip(specs[1:],out)]
shutil.rmtree(d)
