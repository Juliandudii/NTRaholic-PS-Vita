# ahead_sim.py <MB the background thread unpacks per frame>: plays the recorded runs against order.bin; prints the frames in which the main thread would have to unpack most itself
import glob,struct,collections,os,sys,zlib
S='/tmp/claude-0/s/686048721286/scratchpad/'; RATE=float(sys.argv[1])*1e6; ON=len(sys.argv)<3
d=open(S+'vdata/textures.pack','rb'); m,v,n,s=struct.unpack('<4sIII',d.read(16)); E=[struct.unpack('<qIHHHHHHHHBBBBIIQ',d.read(48)) for _ in range(n)]; Z=[e[15] for e in E]
b=open('/home/user/ntraholic-vita-port/port/tailor/order.bin','rb').read(); _,_,_,_,np,ns=struct.unpack_from('<4sIIIII',b,0); q=struct.unpack_from('<%dH'%ns,b,24+12*np); P={k:q[a:a+c] for k,a,c in (struct.unpack_from('<III',b,24+12*i) for i in range(np))}
W=[]; H=collections.Counter()
for f in glob.glob(S+'v2/60/ord/*.ord'):
    ev=collections.defaultdict(list); last=0
    for l in open(f):
        if l[0]=='p': ev[last].append(('p',int(l.split()[1],16),l.split(' ',2)[2])); continue
        i,t=map(int,l.split()); last=t
        if i<n: ev[t].append(('u',i,0))
    ready=set(); queue=[]; left={}; lst=(); scene=(); pos=nxt=0; ah=0; story=False
    for t in range(0,(max(ev) if ev else 0)+1):
        late=0
        for k,x,name in ev.get(t,()):
            if k=='p':
                if name.startswith('scene'): wh='@'+name[6:].strip(); scene=P.get(x,()); lst=scene; story=False; pos=nxt=0; ah=0
                elif x in P: lst=P.get(zlib.crc32((name.strip()+wh).encode()),P[x]); story=True; pos=nxt=0; ah=0
                continue
            if x not in ready:
                late+=left.pop(x,Z[x]); ready.add(x)
            if story and ON:
                w=lst[pos:nxt]
                if x in w: p=pos+w.index(x)
                elif x in lst[:pos] or x not in lst[nxt:]: continue
                else: p=nxt+lst[nxt:].index(x)
                for y in range(pos,p+1):
                    if y<nxt: ah-=Z[lst[y]]
                pos=p+1; nxt=max(nxt,pos)
        if ON:
            for _ in range(4):
                if nxt>=len(lst) or ah>=(48e6 if story else 88e6): break
                x=lst[nxt]; nxt+=1; ah+=Z[x]
                if x not in ready and x not in left: left[x]=Z[x]; queue.append(x)
        r=RATE
        while queue and r>0:
            x=queue[0]
            if x not in left: queue.pop(0); continue
            u=min(r,left[x]); left[x]-=u; r-=u
            if left[x]<=0: del left[x]; ready.add(x); queue.pop(0)
        if t>=470 and late: W.append((late,os.path.basename(f)[:-4],t)); H[min(40,int(late//250000))]+=1
W.sort(reverse=True); print('worst:',', '.join('%.2f MB %s %d'%(a/1e6,b,c) for a,b,c in W[:12])); print('moments with more than 1 MB: %d, more than 0.5 MB: %d, all: %d'%(sum(w[0]>1e6 for w in W),sum(w[0]>5e5 for w in W),len(W)))
