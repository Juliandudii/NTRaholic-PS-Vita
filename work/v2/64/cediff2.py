import re
S='/tmp/claude-0/s/686048721286/scratchpad/v2/64/'
def rd(f):
    o=[]
    for l in open(S+f,errors='replace'):
        m=re.search(r'camera ([-\d.]+),([-\d.]+) size ([-\d.]+)',l)
        if m: o.append((l[0],*map(float,m.groups())))
    return o
a,b=rd(__import__('sys').argv[1]),rd(__import__('sys').argv[2]); w={}
for x,y in zip(a,b): w.setdefault(x[0],[]).append((abs(x[1]-y[1])/ (2*x[3]*960/544), abs(x[2]-y[2])/(2*x[3])))
for k,v in w.items(): print('place',k,'camera apart, in parts of the screen: x mean %.4f most %.4f, y mean %.4f most %.4f'%(sum(e[0] for e in v)/len(v),max(e[0] for e in v),sum(e[1] for e in v)/len(v),max(e[1] for e in v)))
