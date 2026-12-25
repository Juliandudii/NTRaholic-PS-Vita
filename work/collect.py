# collect.py <folder>: copies my own scripts, test lists, notes and test saves (nothing of the game's files, no pictures, no results) into <folder>
import os, shutil, sys
S = '/tmp/claude-0/s/686048721286/scratchpad'; out = sys.argv[1]; took = {}
BAD = ('__pycache__', 'gal', 'spell', 'refport', 'textassets', 'node_modules', 'cache', 'album')
def bad(rel): return any(p in BAD or 'before' in p or p.startswith(('mid_', 'clean', 'pvw', 'dh.', 'dd.')) for p in rel.split('/')[:-1])
def take(p, most=200000):
    rel = os.path.relpath(p, S)
    if rel in took or not os.path.isfile(p) or os.path.islink(p) or bad(rel) or os.path.getsize(p) > most: return
    q = os.path.join(out, rel); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copyfile(p, q); shutil.copymode(p, q); took[rel] = os.path.getsize(p)
for f in os.listdir(S):
    if f.endswith(('.sh', '.py')): take(os.path.join(S, f))
for top in ('scripts', 'scripts61', 'scripts65', 'scripts67', 'scripts69'):
    for d, ds, fs in os.walk(os.path.join(S, top)):
        for f in fs:
            if f.endswith(('.sh', '.py', '.md', '.txt', '.cpp', '.h', '.js', '.html', '.cs')): take(os.path.join(d, f))
for f in os.listdir(os.path.join(S, 'a9')):
    if f.endswith(('.sh', '.py', '.cpp', '.h')): take(os.path.join(S, 'a9', f))
for d, ds, fs in os.walk(os.path.join(S, 'v2')):
    rel = os.path.relpath(d, S)
    if rel == 'v2/72' or rel.startswith('v2/72/try') or rel.count('/') > 3 or bad(rel + '/x') or os.path.exists(os.path.join(d, 'make_pack.py')) or os.path.exists(os.path.join(d, 'il2c')): ds[:] = []; continue
    for f in fs:
        if f.endswith(('.sh', '.py', '.lst', '.js')): take(os.path.join(d, f), 80000)
lists = [r for r in took if r.endswith('.lst')]
for r in lists: # the test scripts that the lists name
    for line in open(os.path.join(S, r), errors='replace'):
        p = line.strip().split(' ')[0]
        if p.endswith('.txt') and p.startswith(S + '/'): take(p, 120000)
for g in ('v2/70/tw', 'v2/70/as', 'v2/71/sp', 'v2/71/long', 'v2/71/leak', 'v2/70/hb'):
    b = os.path.join(S, g)
    if os.path.isdir(b):
        for f in os.listdir(b):
            if f.endswith('.txt'): take(os.path.join(b, f), 20000)
for r in ('v2/60/reg.lst', 'v2/60/reg_real.lst', 'v2/60/chatnames.txt', 'v2/71/real.lst', 'v2/70/final_reply_31.md', 'v2/new/BUILDING_new.md'): take(os.path.join(S, r))
for f in os.listdir(S): # my test saves, without their pictures
    if f.startswith('sv_') and os.path.isdir(os.path.join(S, f)):
        for d, ds, fs in os.walk(os.path.join(S, f)):
            for g in fs:
                if not g.endswith(('.picture', '.png', '.jpg')): take(os.path.join(d, g), 400000)
top = {}
for r, n in took.items(): k = '/'.join(r.split('/')[:2]) if r.startswith('v2') else r.split('/')[0]; a = top.setdefault(k, [0, 0]); a[0] += 1; a[1] += n
print(len(took), 'files', sum(took.values()) // 1024, 'KB'); print(', '.join(f'{k} {a[0]}/{a[1]//1024}K' for k, a in sorted(top.items(), key=lambda x: -x[1][1])[:16]))
