import numpy as np,glob,os
S='/tmp/claude-0/s/686048721286/scratchpad/v2/'; rows=[]
for f in sorted(glob.glob(S+'cmpo/*/*.th')):
    g=f.replace('/cmpo/','/cmpn/')
    if not os.path.exists(g): continue
    a=np.fromfile(f,np.uint8); b=np.fromfile(g,np.uint8); Z=34*60*3; n=min(len(a),len(b))//Z
    if not n: rows.append((999,0,0,0,f[len(S)+5:],len(a)//Z,len(b)//Z)); continue
    a=a[:n*Z].reshape(n,34,60,3).astype(int); b=b[:n*Z].reshape(n,34,60,3).astype(int); d=abs(b-a).max(-1); k=d.reshape(n,-1); worst=(k>28).sum(1); i=int(worst.argmax()); m=(b.mean((1,2,3))-a.mean((1,2,3)))
    y,x=np.unravel_index(k[i].argmax(),(34,60)); rows.append((int(worst[i]),i,int(k[i].max()),round(float(m[i]),1),f[len(S)+5:-3],n,(int(x),int(y)),round(float(m[abs(m).argmax()]),1)))
rows.sort(key=lambda r:-r[0]); print(len(rows),'runs; without any block over 28:',sum(r[0]==0 for r in rows)); [print(r) for r in rows[:22]]
