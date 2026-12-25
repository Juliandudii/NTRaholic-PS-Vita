import json,sys
S='/tmp/claude-0/s/686048721286/scratchpad/'
def rd(f):
    d={}
    for l in open(f):
        c=l.rstrip('\n').split('\t')
        if c[0] in 'TS': d[(c[0],c[1],c[2])]=c
    return d
a=rd(S+'v2/new/born/pictures.tsv'); b=rd(S+'v2/60/pictures_new.tsv'); FILES=["globalgamemanagers","globalgamemanagers.assets","resources.assets"]+[f"level{i}" for i in range(8)]+[f"sharedassets{i}.assets" for i in range(8)]
names={(t['file'],t['pid']):t for t in json.load(open(S+'textures.json'))}
print(len(a),len(b),set(a)^set(b)); v=[]; px=0
for k in a:
    i=3 if k[0]=='T' else 5; x,y=float(a[k][i]),float(b[k][i])
    if abs(x/y-1)>.02:
        t=names.get((FILES[int(k[1])],int(k[2])),{}); w,h=t.get('w',0),t.get('h',0)
        if k[0]=='T' and int(a[k][7]): w,h=int(a[k][7]),int(a[k][8])
        if k[0]=='S': w,h=int(a[k][8]),int(a[k][9])
        d=w*h*(y*y-x*x); px+=d; v.append((d,k,t.get('name','?'),w,h,x,y))
v.sort(reverse=True); print(len(v),'changed, %.1f million pixels more'%(px/1e6))
for e in v[:int(sys.argv[1])]: print('%.2f M'%(e[0]/1e6),*e[1:])
