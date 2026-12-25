# edge-following enlargement by two for flat drawn art (premultiplied float32 RGBA in, 0..255), after the published xBR rules
import numpy as np
def up2(p):
    H,W=p.shape[:2]; q=np.pad(p,((2,2),(2,2),(0,0)),'edge'); w=np.array([.299*1.6,.587*1.6,.114*1.6,1.4],np.float32)
    g=lambda dy,dx: q[2+dy:2+dy+H,2+dx:2+dx+W]
    out=np.repeat(np.repeat(p,2,0),2,1)
    # distance: brightness mostly, a bit of colour
    Y=(q[:,:,:3]@np.array([.299,.587,.114],np.float32)); U=(q[:,:,2]-Y)*.4; V=(q[:,:,0]-Y)*.5; A=q[:,:,3]; F=np.stack([Y*1.0,U,V,A*.8],2)
    f=lambda dy,dx: F[2+dy:2+dy+H,2+dx:2+dx+W]
    d=lambda a,b: np.abs(f(*a)-f(*b)).sum(2)
    for r in range(4):
        # rotate the neighbourhood: (y,x) -> corner r
        R=[lambda y,x:(y,x),lambda y,x:(-x,y),lambda y,x:(-y,-x),lambda y,x:(x,-y)][r]
        E=(0,0); nb={k:R(*v) for k,v in dict(A=(-1,-1),B=(-1,0),C=(-1,1),D=(0,-1),F=(0,1),G=(1,-1),H=(1,0),I=(1,1),F4=(0,2),I4=(1,2),H5=(2,0),I5=(2,1),C4=(-1,2),G5=(2,-1)).items()}
        D=lambda a,b: d(E if a=='E' else nb[a],E if b=='E' else nb[b])
        eh=D('E','H'); ef=D('E','F'); ex=(eh>1)&(ef>1); hf=D('H','F'); ei=D('E','I')
        e=D('E','C')+D('E','G')+D('I','H5')+D('I','F4')+4*hf; i=D('H','D')+D('H','I5')+D('F','I4')+D('F','B')+4*ei
        t=12.; eq=lambda a,b: D(a,b)<t
        rule=(~eq('F','B')&~eq('H','D'))|(eq('E','I')&~eq('F','I4')&~eq('H','I5'))|eq('E','G')|eq('E','C')
        on=ex&(e<i)&rule; weak=ex&(e<=i)&~on
        ke=D('F','G'); ki=D('H','C'); ex2=(D('E','C')>1)&(D('B','C')>1); ex3=(D('E','G')>1)&(D('D','G')>1)
        left=on&(2*ke<=ki)&ex3; up=on&(ke>=2*ki)&ex2; both=left&up
        px=np.where((ef<=eh)[:,:,None],g(*nb['F']),g(*nb['H']))
        a3=np.where(both,.875,np.where(left|up,.75,np.where(on,.5,np.where(weak,.25,0)))).astype(np.float32)
        aL=np.where(left,.25,0).astype(np.float32); aU=np.where(up,.25,0).astype(np.float32)
        # sub-pixels of the corner: N3 is the corner itself, N2 beside it towards G, N1 towards C
        def sub(v): y,x=R(*v); return ((y+1)//2,(x+1)//2)
        for v,al in (((1,1),a3),((1,-1),aL),((-1,1),aU)):
            y,x=sub(v); t_=out[y::2,x::2]; m=al>0
            if m.any(): t_[m]+=(px[m]-t_[m])*al[m][:,None]
    return out
