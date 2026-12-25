# which game objects carry bodies and which colliders belong to them (names of physics objects only)
import sys,os,collections,UnityPy
G=sys.argv[1]
for f in ['level1','level2','level3','level5','level6','level7']:
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    go={};tr={};of={};rb={};col=collections.defaultdict(list)
    for o in sf.objects.values():
        n=o.type.name
        if n=='GameObject': t=o.read_typetree(); go[o.path_id]=(t['m_Name'],t['m_IsActive'],t['m_Layer'],t['m_Tag'])
        elif n in('Transform','RectTransform'): t=o.read_typetree(); tr[o.path_id]=(t['m_GameObject']['m_PathID'],t['m_Father']['m_PathID']); of[t['m_GameObject']['m_PathID']]=o.path_id
        elif n=='Rigidbody2D': t=o.read_typetree(); rb[t['m_GameObject']['m_PathID']]=(t['m_Mass'],t['m_Constraints'])
        elif n.endswith('Collider2D'): t=o.read_typetree(); col[t['m_GameObject']['m_PathID']].append((n[:-10],t['m_IsTrigger'],t['m_Enabled'],o.path_id))
    c=collections.Counter()
    for g,l in col.items():
        x=of[g]; path=[]; b=None
        while x:
            gg=tr[x][0]; path.append(go[gg][0]); 
            if b is None and gg in rb: b=len(path)-1
            x=tr[x][1]
        act=all(go[tr[y][0]][1] for y in [of[g]])
        for k in l: c[(k[0],'trigger' if k[1] else 'solid','on' if k[2] else 'off','body:%s'%('none' if b is None else 'self' if b==0 else 'parent%d'%b),'mass %g c%d'%rb[tr[of[g]][0] if b==0 else [y for y in rb if go[y][0]==path[b]][0]] if b is not None else '','layer%d tag%d'%go[g][2:],'root:'+path[-1] if len(path)>1 else 'top')]+=1
    print(f); 
    for k,v in c.most_common(28): print('  ',v,k)
    for g in rb:
        if g not in col: print('   body without own collider:',go[g][0],rb[g])if f!='level5' else 0
