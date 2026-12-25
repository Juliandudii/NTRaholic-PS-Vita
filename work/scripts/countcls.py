import sys,os,json,struct,UnityPy
from collections import Counter
G,S,f=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json')); env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; c=Counter()
for o in sf.objects.values():
    n=o.type.name
    if n=='MonoBehaviour': n=ms.get(str(struct.unpack_from('<iq',o.get_raw_data(),16)[1]),['','','?'])[2]
    c[n]+=1
w='PlayableDirector TimelineAsset AnimationTrack AudioTrack ActivationTrack ControlTrack SignalTrack CinemachineTrack CinemachineVirtualCamera SkeletonAnimation SkeletonDataAsset PsLayerSprite PostProcessProfile ParticleSystem SpriteMask TrailRenderer Canvas Image Text Button Localize Animator AnimatorController RenderTexture Font AudioClip Rigidbody2D BoxCollider2D'.split()
json.dump({k:c[k] for k in w if c[k]},open(f'{S}/cnt_{f}.json','w'))
