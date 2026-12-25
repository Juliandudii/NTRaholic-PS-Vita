import json,sys
want=sys.argv[1:]
T=json.load(open('/tmp/claude-0/s/686048721286/scratchpad/textures.json'))
print(T[0])
for n in want:
    r=[(t['file'],t['pid'],t['w'],t['h']) for t in T if t['name']==n]
    print(n, r[:6])
