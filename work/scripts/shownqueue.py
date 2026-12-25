"""queue.py <dir of alltimes> [name filter]: plays the measured processor times of every picture against the console's display: how many pictures come a 1/60 s late on the screen, for 2 and 3 display buffers and several times of the graphics chip.
Rules (vitaGL's vglSwapBuffers + the system's display queue): the hand-over of picture i waits until fewer than (buffers - 1) pictures are pending; the chip starts with picture i when the program has finished it, the chip has finished picture i-1 and its buffer is no longer shown; a finished picture is shown at the next refresh of the screen, one per refresh."""
import sys,glob,re,os,math
d=sys.argv[1]; pick=sys.argv[2] if len(sys.argv)>2 else ''; T=1000/60; runs=[]; N=int(sys.argv[3]) if len(sys.argv)>3 else 4
for t in sorted(glob.glob(d+'/*.tsv')):
    n=os.path.basename(t)[:-4]
    if pick and not re.search(pick,n): continue
    log=open(d+'/'+n+'.log',errors='replace').read() if os.path.exists(d+'/'+n+'.log') else ''; black=[]; on=None
    for m in re.finditer(r'\[black\] (\d+) (\d)',log):
        if m[2]=='1': on=int(m[1])
        elif on is not None: black.append((on,int(m[1]))); on=None
    if on is not None: black.append((on,10**9))
    rows=[]
    for l in open(t):
        if l.startswith('F\t'):
            a=l.split('\t'); tick=int(a[1]); ms=int(a[2])/444000; rows.append((tick,ms,any(x-1<=tick<=y+1 for x,y in black) or ms>200))
    runs.append((n,rows))
total=sum(len(r) for _,r in runs); hid=sum(h for _,r in runs for _,_,h in r)
print('%d pictures in %d runs, %d of them black or a change of scene; processor over 16.7 ms: %d, of these visible %d'%(total,len(runs),hid,sum(m>T for _,r in runs for _,m,_ in r),sum(m>T and not h for _,r in runs for _,m,h in r)))
for buf in (2,3):
    for G in (6,8,10,12.5,14):
        late=0; where=[]
        for n,rows in runs:
            c=0.0; V=[-3*T,-2*T,-T]; done=-T; V=[V[0],V[1],V[2]]
            for tick,ms,h in rows:
                e=c+ms; free=V[-1] if buf==2 else V[-2]                    # when the buffer it draws to left the screen
                g=max(e,done,free)+(0.5 if h else G); done=g
                v=max((math.floor(g/T+1e-9)+1)*T,V[-1]+T)
                miss=round((v-V[-1])/T)-1 if tick>rows[0][0]+4 else 0
                if miss>0 and not h: late+=miss; where.append((miss,n,tick,ms))
                wait=V[-1] if buf==2 else V[-2]                            # the hand-over waits for a place in the queue
                c=max(e,wait); V.append(v)
                if len(V)>8: del V[0]
        print('%d buffers, graphics chip %.1f ms: %d refreshes without a new picture outside black (%.4f %% of all)%s'%(buf,G,late,100*late/total,': '+', '.join('%s %d (%.1f ms)'%(n,t,m) for _,n,t,m in sorted(where,key=lambda w:-w[3])[:N]) if where else ''))
