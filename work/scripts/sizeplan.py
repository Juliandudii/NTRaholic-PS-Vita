# merges measured and derived sizes: k = PC pixels per Vita screen pixel for every picture
import sys,json,collections,glob; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts')
import densum as D
S='/tmp/claude-0/s/686048721286/scratchpad/'
stat={}
for f in glob.glob(S+'v2/stat*.tsv'):
    for l in open(f):
        c=l.rstrip('\n').split('\t')
        if c[0]=='sprite': continue
        k=(int(c[0]),int(c[1])); v=float(c[3])
        if k not in stat or v<stat[k][0]: stat[k]=(v,c[2])
cont=collections.defaultdict(set)
for p,f,pid in json.load(open(S+'rescontainer.json')): cont[(f,pid)].add(p)
def folder(k):
    t=D.names[k]; ps=cont.get((t['file'],t['pid']),())
    return sorted(x.rsplit('/',1)[0] if '/' in x else '' for x in ps)[0] if ps else None
K={}; why=collections.Counter()
for k in D.names:
    e=D.d.get(k)
    if e and e['big']>30: K[k]=(e['avg'],'seen',e)
    elif k in stat: K[k]=(stat[k][0],'scene',None)
grp=collections.defaultdict(list)
for k,(v,w,e) in K.items():
    f=folder(k)
    if f: t=D.names[k]; grp[(f,)].append(v); grp[(f,t['w'],t['h'])].append(v)
def med(v): v=sorted(v); return v[len(v)//2]
for k,t in D.names.items():
    if k in K: continue
    f=folder(k)
    if (f,t['w'],t['h']) in grp: K[k]=(med(grp[(f,t['w'],t['h'])]),'same size in folder',None)
    elif f and (f,) in grp: K[k]=(med(grp[(f,)]),'folder',None)
if __name__=='__main__':
    for k in K: why[K[k][1]]+=1
    print(why,'missing',len(D.names)-len(K)); m=collections.Counter()
    for k,t in D.names.items():
        if k not in K: m[(folder(k) or t['file'],t['w'],t['h'])]+=1
    print(len(m)); print([ (x[1],x[2],n) for x,n in m.most_common(60)])
    both=[(D.d[k]['avg'],stat[k][0]) for k in stat if k in D.d and D.d[k]['big']>30]; r=sorted(a/b for a,b in both); print('seen/derived for',len(r),'pictures: 10/50/90 %',[round(r[int(q*(len(r)-1))],2) for q in (.1,.25,.5,.75,.9)])
