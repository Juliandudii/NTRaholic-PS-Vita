"""symbols.py <nm program> <program> <result> [object files...]: address, size, flag and name of every function, for a9.cpp.
The functions of these object files are the simulated console's own: their time is left out."""
import subprocess, sys
nm, elf, out = sys.argv[1:4]; sim = set()
for o in sys.argv[4:]:
    for l in subprocess.run([nm, '--defined-only', o], capture_output=True, text=True).stdout.splitlines():
        p = l.split()
        if len(p) >= 3 and p[1] in 'tTwW': sim.add(p[2])
keep = {'go', 'sim_main', 'sim_start', 'thr_run', 'sim_bot', 'sceClibMemcpy', 'sceClibMemset', 'sceClibMemmove', 'sceClibMemcmp'}; rows = {}
raw = [l.split() for l in subprocess.run([nm, '-n', '-S', '--defined-only', elf], capture_output=True, text=True).stdout.splitlines()]
names = [r[-1] for r in raw if r[-2] in 'tTwW']; nice = subprocess.run([nm.replace('nm', 'c++filt') if 'eabi-nm' in nm else 'c++filt'], input='\n'.join(names), capture_output=True, text=True).stdout.split('\n'); i = 0
for r in raw:
    if r[-2] not in 'tTwW': continue
    n = nice[i]; m = r[-1]; i += 1
    if m.startswith('$'): continue
    a = int(r[0], 16) & ~1; z = int(r[1], 16) if len(r) == 4 else 0
    if a in rows and rows[a][0] >= z: continue
    rows[a] = (z, 1 if m in sim and m not in keep else 0, n[:300])
with open(out, 'w') as f:
    for a in sorted(rows): f.write('%x %x %d %s\n' % ((a,) + rows[a]))
print(len(rows), 'functions', sum(r[1] for r in rows.values()), 'left out')
