import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/props.py'
sub(f,"s.ink(a, smooth=False); s.fill(s.moved(s.last * 0, 0, 0), PEN)","s.ink(a, smooth=False)")
sub(f,"    s.clear(~inside); return s\n","    lid = s.poly([at(0, 0, 184), at(84, 0, 184), at(84, 0, 172), at(84, 84, 172), at(0, 84, 172), at(0, 84, 184)]); s.clear(~inside | grown(lid)); return s\n")
f='art/make_pack.py'
sub(f,'import brush, outdoors, skin, toys\n','import brush, goods, outdoors, props, skin, toys\n')
sub(f,'DOTS = {"outdoors": (("", .8395), ("_2", 1.679))}  #','DOTS = {"outdoors": (("", .8395), ("_2", 1.679)), "goods": (("", 1.0),), "props": (("", 1.0),)}  #')
sub(f,'''    module, name, scale = job; return np.asarray(getattr(sys.modules[module], "JOBS")[name]().drawn(scale))''','''    module, name, scale = job; s = getattr(sys.modules[module], "JOBS")[name](); return np.asarray(s.image() if name.startswith("town") else s.drawn(scale))''')
