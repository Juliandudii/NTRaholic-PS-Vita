# sync.py: brings the clone of the repository on GitHub up to date: the port's folder, work/ (my scripts, tests and notes), game/ (the game's own content, packed with a password) and STATUS.md
import os, re, shutil, subprocess, sys, filecmp
S = '/tmp/claude-0/s/686048721286/scratchpad'; A = '/home/user/ntraholic-vita-port'; R = '/home/user/ntraholic-ps-vita'
W = os.path.join(S, 'v2/72/work_new'); os.makedirs(W, exist_ok=True)
subprocess.run([sys.executable, '-I', S + '/v2/72/collect.py', W], check=True)
for n in ('STATUS.md', 'CLAUDE.md', 'NOTES.md', 'setup.sh', 'requirements.txt', 'backup.sh', 'sync.py', 'collect.py'):
    p = os.path.join(S, 'v2/72', n)
    if os.path.exists(p): shutil.copyfile(p, os.path.join(W, n)); shutil.copymode(p, os.path.join(W, n))
def files(root, skip=()):
    r = {}
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in ('__pycache__', 'build', '.git', 'obj', 'bin') and os.path.relpath(os.path.join(d, x), root) not in skip]
        for f in fs:
            if not f.endswith('.pyc'): r[os.path.relpath(os.path.join(d, f), root)] = os.path.join(d, f)
    return r
want = files(A); want.update({'work/' + k: v for k, v in files(W).items()}); want.update({'game/' + k: v for k, v in files(S + '/v2/72/game').items()})
for k in ('STATUS.md', 'CLAUDE.md'): want[k] = want.pop('work/' + k)
for k in ('ntraholic.vpk', 'ntraholic.elf'): want.pop(k, None) # they are in game/ntraholic-vpk.7z
new = 0
for k, v in want.items():
    q = os.path.join(R, k)
    if os.path.exists(q): shutil.copymode(v, q)
    if not os.path.exists(q) or not filecmp.cmp(v, q, shallow=False): os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copyfile(v, q); shutil.copymode(v, q); new += 1
gone = [k for k in files(R) if k not in want and k != '.gitignore']
for k in gone: os.remove(os.path.join(R, k)) # only copies in the clone
print(new, 'files new or changed,', len(gone), 'gone,', len(want), 'in all')
