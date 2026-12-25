# complete6.py <part> <parts> <seconds> <out.tsv>: every sound of the game against sounds.pack: same length, same loudness course, how well they match. Numbers only
import sys,os,struct,zlib,time,io
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import numpy as np, convert, soundfile
from fmod_toolkit import raw_to_wav
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); part,parts,limit=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); out=sys.argv[4]; t0=time.time()
f=open(S+'/vnew/sounds.pack','rb'); _,_,n,start=struct.unpack('<4sIII',f.read(16)); T={}
for i in range(n): pid,crc,rate,cnt,ch,size,_,off=struct.unpack('<qIIIIIIQ',f.read(40)); T[(crc,pid)]=(rate,cnt,ch,size,off)
done={tuple(l.split('\t')[:2]) for l in open(out)} if os.path.exists(out) else set(); o=open(out,'a'); k=0
for fi,name in enumerate(convert.FILES):
    a=convert.Asset(os.path.join(G,name))
    for pid,q in a.objects.items():
        if q[0]!=83: continue
        k+=1
        if k%parts!=part or (str(fi),str(pid)) in done: continue
        if time.time()-t0>limit: print('time is up',part); sys.exit(3)
        ch,rate,src,off,size=convert.sound_info(a.read(pid)); e=T.get((zlib.crc32(name.lower().encode()),pid))
        if not src or not size: o.write(f'{fi}\t{pid}\tempty in the game\t{e is not None}\n'); continue
        if e is None: o.write(f'{fi}\t{pid}\tMISSING\n'); continue
        with open(os.path.join(G,os.path.basename(src)),'rb') as r: r.seek(off); raw=r.read(size)
        wav=next(iter(raw_to_wav(raw,'s',ch,rate,True).values())); c2,r2=struct.unpack_from('<HI',wav,22); m,=struct.unpack_from('<I',wav,40); x=np.frombuffer(wav[44:44+m//(2*c2)*2*c2],np.int16).reshape(-1,c2).astype(np.float32).mean(1)/32768
        f.seek(e[4]); y,r3=soundfile.read(io.BytesIO(f.read(e[3])),dtype='float32',always_2d=True); y=y.mean(1); L=min(len(x),len(y)); u,v=x[:L],y[:L]; w=max(1,L//200); env=lambda z: np.sqrt(np.add.reduceat(z*z,np.arange(0,L,w))/w); p,q2=env(u),env(v); rms=float(np.sqrt((u*u).mean()+1e-12)); cor=float((u*v).sum()/np.sqrt((u*u).sum()*(v*v).sum()+1e-12)) if rms>1e-4 else 1
        o.write(f'{fi}\t{pid}\t{r2}\t{r3}\t{len(x)}\t{len(y)}\t{rms:.5f}\t{float(np.sqrt((v*v).mean())):.5f}\t{cor:.4f}\t{float(np.abs(p-q2).max()):.4f}\n'); o.flush()
print('part',part,'complete',k,round(time.time()-t0),'s')
