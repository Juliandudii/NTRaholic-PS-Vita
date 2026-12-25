import sys, os, json, UnityPy
from collections import Counter, defaultdict
G=sys.argv[1]
tex={(r['file'].lower(),r['pid']):r for r in json.load(open(sys.argv[2]))}
scenes=["menu","nightmarket","home scene_ryunosuke","balcony","switch_scene","delivery","galaxy_battle","hot_spring"]
# load every serialized file once for type/size lookups
types={}; audio={}
envs={}
for f in os.listdir(G):
    if f.endswith('.assets') or f.startswith('level'):
        env=UnityPy.load(os.path.join(G,f)); envs[f.lower()]=env
        sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
        for o in sf.objects.values(): types[(f.lower(),o.path_id)]=(o.type.name,o.byte_size)
        for o in sf.objects.values():
            if o.type.name=='AudioClip':
                t=o.read_typetree(); audio[(f.lower(),o.path_id)]=dict(name=t['m_Name'],load=t['m_LoadType'],ch=t['m_Channels'],hz=t['m_Frequency'],len=t['m_Length'],size=t['m_Resource']['m_Size'],fmt=t['m_CompressionFormat'],pre=t['m_PreloadAudioData'],src=t['m_Resource']['m_Source'])
json.dump({f"{k[0]}|{k[1]}":v for k,v in audio.items()},open('audio.json','w'),ensure_ascii=False)
def scene_level(i): return f'level{i}'
summary={}
for i,s in enumerate(scenes):
    f=f'sharedassets{i}.assets'
    env=envs[f]; sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
    pd=[o for o in sf.objects.values() if o.type.name=='PreloadData']
    keys=set()
    for o in pd:
        t=o.read_typetree()
        for p in t['m_Assets']:
            fid=p['m_FileID']; pid=p['m_PathID']
            fn=f if fid==0 else os.path.basename(sf.externals[fid-1].path).lower()
            keys.add((fn,pid))
    cnt=Counter(); b=Counter()
    texb=0; big=[]
    for k in keys:
        ty,sz=types.get(k,('?(builtin)',0)); cnt[ty]+=1
        if k in tex: texb+=tex[k]['bytes']; big.append(tex[k])
    ab=sum(audio[k]['size'] for k in keys if k in audio)
    big.sort(key=lambda r:-r['bytes'])
    summary[s]=dict(textures=len(big),tex_MB=round(texb/1e6,1),audio=sum(1 for k in keys if k in audio),audio_MB=round(ab/1e6,1))
    print(f"\n### scene {i} {s}: preload objects={len(keys)} textures={len(big)} TEXTURE MEM={texb/1e6:.1f} MB  audio clips={summary[s]['audio']} ({ab/1e6:.1f} MB compressed)")
    print("   ", dict(cnt.most_common(12)))
    for r in big[:12]: print(f"      {r['bytes']/1e6:7.1f} MB {r['w']}x{r['h']} {r['fmt']:7s} {r['name']}")
    json.dump([list(k) for k in keys],open(f'preload_{i}.json','w'))
print(json.dumps(summary,indent=1))
