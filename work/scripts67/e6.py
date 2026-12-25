import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/make_pack.py'
sub(f,'import brush, skin, toys\n','import brush, outdoors, skin, toys\n')
sub(f,'''*skin.JOBS, *toys.JOBS)]
''','''*skin.JOBS, *toys.JOBS)]
DOTS = {"outdoors": (("", .8395), ("_2", 1.679))}  # drawings on the grid of the game's sprites, made with sprite.py: in which sizes each of a module's is stored. .8395: as large as the sprites are on the balcony, 1.679: when the view comes twice as close
''')
sub(f,'''def main():
''','''def dots(job):
    module, name, scale = job; return np.asarray(getattr(sys.modules[module], "JOBS")[name]().drawn(scale))


def dotted():
    """All of them: the name in the pack and the picture."""
    jobs = [((m, n, k), n + end) for m, sizes in DOTS.items() for n in sys.modules[m].JOBS for end, k in sizes]
    with multiprocessing.get_context("fork").Pool() as pool: return {name: Image.fromarray(a) for (_, name), a in zip(jobs, pool.map(dots, [j for j, _ in jobs], 4))}


def main():
''')
sub(f,'import os, subprocess, sys, tempfile, zlib','import multiprocessing, os, subprocess, sys, tempfile, zlib')
sub(f,'''pics = dict(heart(), boot=Image.open(os.path.join(PORT, "vita", "art", "boot.png")))
''','''small = dotted(); pics = dict(heart(), boot=Image.open(os.path.join(PORT, "vita", "art", "boot.png")), **small)
''')
sub(f,'[("port", zlib.crc32(n.encode()), d, k) for n, d, k in OWN]:','[("port", zlib.crc32(n.encode()), d, k) for n, d, k in OWN + [(n, n, 0) for n in small]]:')
