"""spot.py "<scene> <kind> <name>" <frame> <A> <B>: where two programs differ in one picture: the largest spots, by numbers"""
import sys,os,shutil,subprocess,tempfile,numpy as np
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad'; what,fr,A,B=sys.argv[1:5]; sc,kind,name=what.split(); fr=int(fr); d=tempfile.mkdtemp(prefix='sp.',dir=S+'/v2/62')
open(d+'/t','w').write('20 load 2\n'+('300 scene %s\n'%sc if sc!='2' else '')+'450 bot speed 20\n460 bot %s %s\n%d shot x\n'%(kind,name,fr))
def start(tag,spec):
    b,port,data=spec.split(':')[:3]; more=dict(x.split('=') for x in spec.split(':')[3:]); sv=d+'/sv_'+tag; shutil.copytree(S+'/sv_A',sv); os.mkdir(d+'/'+tag); env=dict(os.environ,AREA='111',GAME_FAST='1',CLOCK='1766430000',GAME_SEED='5',BOT_QUIT='1',**more); env.pop('PLAIN',None)
    return subprocess.Popen([S+'/'+b+'/ntraholic',S+'/'+data,'--shots',d+'/'+tag,'--save',sv,'--scene','0','--frames',str(fr+3),'--script',d+'/t'],cwd=port,env=env,stdout=open(d+'/'+tag+'.log','w'),stderr=subprocess.STDOUT)
p=[start('a',A),start('b',B)]; [q.wait() for q in p]
X,Y=[np.asarray(Image.open(d+'/'+t+'/x.png').convert('RGB')).astype(int) for t in 'ab']; e=np.abs(X-Y).max(2); print(name,fr,'largest',e.max(),'over 2:',int((e>2).sum()),'over 8:',int((e>8).sum()))
b=e[:e.shape[0]//32*32,:].reshape(-1,32,30,32).max((1,3)); n=(e[:e.shape[0]//32*32,:]>2).reshape(-1,32,30,32).sum((1,3))
for i in np.argsort(-n.ravel())[:6]:
    y,x=divmod(i,30); 
    if n[y,x]: print('  square x %d-%d y %d-%d: %d pixels, largest %d, mean new-old %.2f'%(x*32,x*32+31,y*32,y*32+31,n[y,x],b[y,x],(Y-X)[y*32:y*32+32,x*32:x*32+32].mean()))
shutil.rmtree(d)
