import os, UnityPy
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
for f in ['level%d'%i for i in range(8)]+['resources.assets']:
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; go={}; tr={}; own={}
    objs=[o for o in sf.objects.values() if o.type.name in('GameObject','Transform','RectTransform')] if f!='resources.assets' else [o for o in sf.objects.values() if o.type.name in('GameObject','Transform','RectTransform')]
    for o in objs:
        d=o.read_typetree()
        if o.type.name=='GameObject': go[o.path_id]=d
        else: tr[o.path_id]=d; own[d['m_GameObject']['m_PathID']]=o.path_id
    def path(g):
        out=[]; t=own.get(g)
        while t: d=tr[t]; q=go[d['m_GameObject']['m_PathID']]; out.append(q['m_Name'][:22]+('' if q['m_IsActive'] else '(off)')); t=d['m_Father']['m_PathID']
        return '/'.join(reversed(out))
    for o in sf.objects.values():
        n=o.type.name
        if n=='Camera': d=o.read_typetree(); r=d['m_NormalizedViewPortRect']; p=tr[own[d['m_GameObject']['m_PathID']]]['m_LocalPosition']; print(f,'CAM',path(d['m_GameObject']['m_PathID']),'on' if d['m_Enabled'] else 'OFF','clear',d['m_ClearFlags'],'bg',[round(x,2) for x in d['m_BackGroundColor'].values()],'ortho',d['orthographic'],round(d['orthographic size'],2),'depth',d['m_Depth'],'mask',hex(d['m_CullingMask']['m_Bits']&0xffffffff),'rt',d['m_TargetTexture']['m_PathID'],'vp',[round(x,2) for x in r.values()],'pos',round(p['x'],2),round(p['y'],2),round(p['z'],2))
        elif n=='Canvas': d=o.read_typetree(); print(f,'CANVAS',path(d['m_GameObject']['m_PathID']),'mode',d['m_RenderMode'],'cam',d['m_Camera']['m_PathID'],'plane',d['m_PlaneDistance'],'override',d['m_OverrideSorting'],'layer',d['m_SortingLayerID'],'order',d['m_SortingOrder'],'px',d['m_PixelPerfect'],'ch',d['m_AdditionalShaderChannelsFlag'])
