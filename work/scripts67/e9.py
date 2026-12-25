import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/goods.py'
sub(f,'at = s.iso(22, 11); s.box(at, 0, 0, 0, 17, 17, 21','at = s.iso(22, 25); s.box(at, 0, 0, 0, 17, 17, 21')
sub(f,'for i, (a, b) in enumerate(((3, 34), (10, 41), (5, 30))): m = s.tube([(a + 1, 27 + i * 5.500), (b - 1, 27 + i * 5.500)], 1.5, 1.5); s.part(m, WHITE[1], (s.lit(m, 0, 1), WHITE[2]))',
 'for i, (a, b) in enumerate(((3, 34), (10, 41), (5, 30))): y = 27 + i * 5; m = s.rect(a, y, b - a, 2) | s.rect(a + 1, y - 1, b - a - 2, 4); s.part(m, WHITE[1], (s.rect(a, y + 1, b - a, 3), WHITE[2]))')
