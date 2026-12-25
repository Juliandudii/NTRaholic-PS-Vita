import sys,os,json,struct,collections,UnityPy
G,S=sys.argv[1:3]; ms=json.load(open(S+'/monoscripts.json'))
tot=collections.Counter()
for f in ['level%d'%i for i in range(8)]+['resources.assets','sharedassets0.assets','sharedassets2.assets','sharedassets5.assets','sharedassets6.assets','sharedassets7.assets']:
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    c=collections.Counter()
    for o in sf.objects.values():
        n=o.type.name
        if n=='Rigidbody2D':
            t=o.read_typetree(); c[('RB',t['m_BodyType'],'sim' if t['m_Simulated'] else 'nosim','g=%g'%t['m_GravityScale'],'m=%g'%t['m_Mass'],'ld=%g'%t['m_LinearDrag'],'ad=%g'%t['m_AngularDrag'],'c=%d'%t['m_Constraints'],'fullkin=%d'%t.get('m_UseFullKinematicContacts',0),'cd=%d'%t['m_CollisionDetection'],'ip=%d'%t['m_Interpolate'],'slp=%d'%t['m_SleepingMode'])]+=1
        elif n.endswith('Collider2D'):
            t=o.read_typetree(); c[(n,'trig=%d'%t['m_IsTrigger'],'en=%d'%t['m_Enabled'],'eff=%d'%t['m_UsedByEffector'],'comp=%d'%t.get('m_UsedByComposite',0),'mat=%d'%bool(t['m_Material']['m_PathID']))]+=1
        elif n in('MeshCollider','PhysicsMaterial2D'): c[(n,str(o.read_typetree())[:200])]+=1
    print(f); 
    for k,v in c.most_common(): print('  ',v,k)
env=UnityPy.load(os.path.join(G,'globalgamemanagers')); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
for o in sf.objects.values():
    if o.type.name=='Physics2DSettings': print(o.read_typetree())
    if o.type.name=='TagManager': print(o.read_typetree())
