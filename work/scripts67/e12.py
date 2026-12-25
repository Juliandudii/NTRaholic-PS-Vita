import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/goods.py'
sub(f,"t = np.radians(-14); up = m","t = np.radians(14); up = m")
sub(f,"for l in ([(4, 36), (20, 37), (27, 35), (26, 32)], [(14, 41), (30, 41), (37, 39), (36, 36)]): s.fill(s.tube(l, .8, .8), SKY[2] if not night else SKY[1])",
 "for l in ([(3, 36), (24, 36), (28, 34), (26, 31.500), (23, 33)], [(13, 41), (33, 41), (38, 39), (36, 36), (33, 38)]): s.fill(s.tube(l, .8, .8), SKY[2] if not night else SKY[1])")
