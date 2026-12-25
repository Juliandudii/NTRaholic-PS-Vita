import UnityPy, sys, json, math
S='/tmp/claude-0/s/686048721286/scratchpad'
G=open(S+'/G.txt').read().strip()
env=UnityPy.load(G+'/resources.assets')
f=[x for x in env.files.values()][0]
objs=f.objects
P=json.load(open(S+'/v2/69/ridepaths.json'))
def T(pid): return objs[pid].read_typetree()
def comps(go): return [c['component']['m_PathID'] if 'component' in c else c[1]['m_PathID'] for c in go['m_Component']]
def walk(pid,x,y,sx,sy,depth,rows):
    go=T(pid); cs=[(objs[c].type.name,c) for c in comps(go) if c in objs]
    t=[T(c) for n,c in cs if n in('Transform','RectTransform')][0]
    lp=t['m_LocalPosition']; ls=t['m_LocalScale']; X=x+lp['x']*sx; Y=y+lp['y']*sy; SX=sx*ls['x']; SY=sy*ls['y']
    d=[]
    for n,c in cs:
        if n.endswith('Collider2D'):
            u=T(c); o=u['m_Offset']; e=dict(kind=n[:-10],trig=u['m_IsTrigger'],on=u['m_Enabled'],off=(o['x'],o['y']))
            if 'm_Size' in u: e['size']=(u['m_Size']['x']*SX,u['m_Size']['y']*SY)
            if 'm_Radius' in u: e['r']=u['m_Radius']*max(abs(SX),abs(SY))
            if 'm_Points' in u:
                ps=[q for pa in u['m_Points']['m_Paths'] for q in pa]; e['lo']=(min(q['x'] for q in ps)*SX,min(q['y'] for q in ps)*SY); e['hi']=(max(q['x'] for q in ps)*SX,max(q['y'] for q in ps)*SY); e['n']=len(ps)
            d.append(e)
        if n=='Rigidbody2D':
            u=T(c); d.append(dict(body=u['m_BodyType'],mass=u['m_Mass'],grav=u['m_GravityScale'],drag=u['m_LinearDrag'],freeze=u['m_Constraints']))
        if n=='MonoBehaviour': d.append('script')
    rows.append((depth,go['m_Name'],go['m_Tag'],go['m_IsActive'],round(X,2),round(Y,2),round(SX,2),d))
    for c in t['m_Children']:
        walk(T(c['m_PathID'])['m_GameObject']['m_PathID'],X,Y,SX,SY,depth+1,rows)
out={}
for k,v in sorted(P.items()):
    rows=[]; walk(v[0][1],0,0,1,1,0,rows); out[k]=rows
json.dump(out,open(S+'/v2/69/ride.json','w'))
def fmt(d):
    r=[]
    for e in d:
        if e=='script': r.append('S'); continue
        if 'body' in e: r.append('body%d m%.2g g%.2g drag%.2g fr%d'%(e['body'],e['mass'],e['grav'],e['drag'],e['freeze'])); continue
        s=e['kind']+('*' if e['trig'] else '')+('' if e['on'] else '(off)')
        if 'size' in e: s+=' %.2fx%.2f'%e['size']
        if 'r' in e: s+=' r%.2f'%e['r']
        if 'lo' in e: s+=' %.2f,%.2f..%.2f,%.2f n%d'%(*e['lo'],*e['hi'],e['n'])
        if any(e['off']): s+=' off %.2f,%.2f'%e['off']
        r.append(s)
    return '; '.join(r)
for k in sorted(out):
    if '/item/' in k or 'player' in k or k.endswith(('map','map1','map3')):
        print('##',k)
        for r in out[k][:26]:
            if r[7] or r[0]<2: print('  '*r[0],r[1],r[2],'on' if r[3] else 'off',r[4],r[5],'x%.2f'%r[6],fmt(r[7]))
