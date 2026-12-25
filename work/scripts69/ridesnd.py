import UnityPy
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); env=UnityPy.load(G+'/level5',G+'/globalgamemanagers.assets',G+'/sharedassets5.assets')
f=[x for n,x in env.files.items() if n.endswith('level5')][0]
for o in f.objects.values():
    if o.type.name=='MonoBehaviour':
        try:
            m=o.read(check_read=False); s=m.m_Script.read()
        except Exception as e: continue
        if s.m_ClassName=='sound_manager_flappy_bird':
            go=m.m_GameObject.read(); k=0
            for c in go.m_Component:
                p=c.component.deref()
                if p.type.name=='AudioSource':
                    a=p.read(); 
                    try: cl=a.m_audioClip.read(); print(k,'seconds %.2f'%cl.m_Length,'loop',a.Loop,'vol %.2f'%a.m_Volume,'awake',a.m_PlayOnAwake)
                    except Exception as e: print(k,'none',e)
                    k+=1
        if s.m_ClassName in('landscape_flappy_bird','flappybird_manager'):
            go=m.m_GameObject.read(); print(s.m_ClassName,go.m_Name)
    if o.type.name=='Camera':
        c=o.read(); print('camera',c.m_GameObject.read().m_Name,'size',c.orthographic_size)
    if False:
        t=o.read_typetree(); g=f.objects[t['m_GameObject']['m_PathID']].read(); 
        tr=[c.component.deref() for c in g.m_Component if c.component.deref().type.name in('Transform','RectTransform')][0].read(); print('box',g.m_Name,g.m_Tag,'at %.2f %.2f'%(tr.m_LocalPosition.x,tr.m_LocalPosition.y),'size %.2f %.2f'%(t['m_Size']['x']*tr.m_LocalScale.x,t['m_Size']['y']*tr.m_LocalScale.y),'trigger',t['m_IsTrigger'],'on',g.m_IsActive)
