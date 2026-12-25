import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/goods.py'
sub(f,"s.part(m, tones[0], (s.lit(m, 3 * k, 4 * k), tones[2]), (s.lit(m, 1.500 * k, 2 * k), tones[1]) if k > 1.500 else (s.lit(m, 3 * k, 4 * k), tones[2]))",
      "s.part(m, tones[0], (s.lit(m, 3 * k, 4 * k) & (s.Y > y - k), tones[2]), pen=pen)")
sub(f,"def cloud(s, x=22, y=20, k=1.0, tones=(WHITE[0], WHITE[1], WHITE[2]), face=False):","def cloud(s, x=22, y=20, k=1.0, tones=(WHITE[0], WHITE[1], WHITE[2]), face=False, pen=None):")
sub(f,"cloud(s, 22, 17, .95, (WHITE[1], WHITE[2], WHITE[2]))","cloud(s, 22, 15, .95, (WHITE[1], WHITE[2], WHITE[2]))")
