# colliders of the ride's prefabs and scene: names, tags, sizes (numbers only)
import UnityPy, sys, json
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
env=UnityPy.load(G+'/resources.assets', G+'/globalgamemanagers.assets', G+'/globalgamemanagers')
rm=None
paths={}
for o in env.objects:
    if o.type.name=='ResourceManager':
        d=o.read_typetree()
        for k,v in d['m_Container']:
            if 'flappy_bird_prefab' in k: paths.setdefault(k,[]).append((v['m_FileID'],v['m_PathID']))
print(len(paths)); 
for k,v in sorted(paths.items()): print(k,v)
json.dump({k:v for k,v in paths.items()},open('/tmp/claude-0/s/686048721286/scratchpad/v2/69/ridepaths.json','w'))
