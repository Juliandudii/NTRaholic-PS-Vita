# Balance of the share prices: random trading, following the news, holding (same rules as engine/apps.cpp is going to use)
import random, statistics as st, math, sys
C=[("Bull Red",42,.020),("E-Day",118,.014),("Kitsune Parcel",64,.012),("Dreamine",27,.034),("Moon Spring Inns",88,.009),("Ramen Taro",33,.012)]
def make(seed,days,rep=(.10,.17),rum=(.12,.24),right=(.85,.60),pull=.055,wrong=.5,scale=(1.1,1.0,.95,1.5,.8,.9)):
    r=random.Random(seed); n=len(C); L=[0.]*n; push=[[] for _ in C]; P=[]; N=[]
    for t in range(days*4):
        if t%4==0:
            k=1 if r.random()<.55 else 2; who=r.sample(range(n),k); day=[]
            for c in who:
                rumour=r.random()<.4; up=r.random()<.5; size=r.uniform(*(rum if rumour else rep))*scale[c]; ok=r.random()<right[rumour]; e=(1 if up else -1)*size*(1 if ok else -wrong); day.append((c,rumour,up)); push[c]=[e*.45,e*.35,e*.20]
            N.append(day)
        P.append([C[i][1]*math.exp(L[i]) for i in range(n)])
        for i in range(n):
            L[i]=L[i]*(1-pull)+r.gauss(0,C[i][2])+(push[i].pop(0) if push[i] else 0)
    return P,N
def play(how,seed,fee,cash=1000,days=30,cap=100,**k):
    P,N=make(seed,days,**k); r=random.Random(seed+999); held=[0]*len(C); m=cash
    def sell(t):
        nonlocal m
        for i in range(len(C)):
            if held[i]: m+=held[i]*P[t][i]*(1-fee); held[i]=0
    for d in range(days-1):
        t=d*4
        if how=="hold":
            if d==0:
                for i in range(len(C)): q=min(cap,int(m/6/(P[t][i]*(1+fee)))) ; q=min(cap,int(cash/6/(P[t][i]*(1+fee)))); held[i]=q; m-=q*P[t][i]*(1+fee)
            if d%7==0 and d: m+=sum(held[i]*P[t][i] for i in range(len(C)))*.02
            continue
        sell(t+0) # what was held over the night
        if how=="random": pick=[r.randrange(len(C))]
        elif how=="reports": pick=[c for c,ru,up in N[d] if up and not ru]
        else: pick=[c for c,ru,up in N[d] if up]
        for c in pick:
            q=min(cap,int(m/len(pick)/(P[t][c]*(1+fee)))) if m>0 else 0; held[c]+=q; m-=q*P[t][c]*(1+fee)
        if "early" in sys.argv: sell(t+3)
    sell((days-1)*4); return m-cash
if __name__=="__main__":
    for fee in (.01,.015,.02):
        for cash in (1000,4000,20000):
            print(f"fee {fee:.3f} start ${cash}: "+"; ".join(f"{h}: mean {st.mean(x):7.0f} median {st.median(x):7.0f} worst tenth {sorted(x)[len(x)//10]:6.0f}" for h in ("random","reports","news","hold") for x in [[play(h,s,fee,cash) for s in range(400)]]))
    P,_=make(5,30); print("range of prices:",[(C[i][0],round(min(p[i] for p in P)),round(max(p[i] for p in P))) for i in range(6)])
