import sys,os,collections,UnityPy
G=sys.argv[1]; c=collections.Counter()
for f in ['level%d'%i for i in range(8)]+['resources.assets']:
    env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    for o in sf.objects.values():
        if o.type.name=='AudioSource':
            t=o.read_typetree(); c[('awake',t['m_PlayOnAwake'],'pitch',round(t['m_Pitch'],3),'loop',t['Loop'],'mute',t['Mute'],'pan2d',t['Pan2D'],'blend',t['panLevelCustomCurve']['m_Curve'][0]['value'] if t['panLevelCustomCurve']['m_Curve'] else None,'mixer',bool(t['OutputAudioMixerGroup']['m_PathID']),'delay',t.get('m_PlayDelay'))]+=1
for k,v in c.most_common(20): print(v,k)
