import struct,io,sys,numpy as np,soundfile as sf
f=open(sys.argv[1],'rb'); h=struct.unpack('<4sIII',f.read(16)); n=h[2]; E=[struct.unpack('<qIIIIIIQ',f.read(40)) for _ in range(n)]
want=[233,235,4164,4206,4259,4458,4801,226,4554,4619,244,219,220,214,236,5114,4436,248,4265]
def feat(x,sr):
    m=x.mean(1) if x.ndim>1 else x; hop=512; fr=1024; k=(len(m)-fr)//hop; w=np.hanning(fr); idx=np.arange(0,k)*hop
    mags=np.stack([np.abs(np.fft.rfft(m[i:i+fr]*w)) for i in idx[:6000]]); fq=np.fft.rfftfreq(fr,1/sr); cen=float((mags*fq).sum()/mags.sum())
    lo=np.log1p(20*mags); fl=np.maximum(0,np.diff(lo,axis=0)).sum(1); fl-=np.convolve(fl,np.ones(43)/43,'same'); ac=np.correlate(fl,fl,'full')[len(fl)-1:]; bpm=np.arange(60,181,1); best=max(bpm,key=lambda b:ac[int(round(60/b*sr/hop))]*np.exp(-.5*(np.log2(b/105)/.6)**2)); on=float((fl>fl.std()*1.5).sum()/(len(fl)*hop/sr)); return best,cen,on,float(ac[int(round(60/best*sr/hop))]/ac[0])
for e in E:
    if e[0] in want:
        f.seek(e[7]); x,sr=sf.read(io.BytesIO(f.read(e[5])),dtype='float32'); rms=float(np.sqrt((x**2).mean())); b,c,o,s=feat(x,sr); print(e[0],'sec %.0f'%(len(x)/sr),'rms %.3f'%rms,'peak %.2f'%np.abs(x).max(),'bpm',b,'sure %.2f'%s,'centre %d Hz'%c,'onsets/s %.1f'%o,'KB',e[5]//1024)
