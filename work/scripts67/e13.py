import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/props.py'
sub(f,"if step: [s.ink([(x - 6, 58), (x, 51), (x + 6, 58)], EYES) or s.ink([(x - 6, 59), (x, 52), (x + 6, 59)], EYES) for x in (45, 74)]",
 "if step: [s.ink([(x - 6, 58 + q), (x, 51 + q), (x + 6, 58 + q)], EYES) for x in (45, 74) for q in (0, 1)]")
