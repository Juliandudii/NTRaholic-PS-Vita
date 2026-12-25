import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/outdoors.py'
sub(f,'s = Sheet(LONG + DEEP_ + 4, BASE + (LONG + DEEP_) // 2 + 6); g = Sheet(s.w, s.h)','s = Sheet(LONG + DEEP_ + 4, BASE + (LONG + DEEP_) // 2 + 16); g = Sheet(s.w, s.h)')
sub(f,'''            for i in range(13 if ripe else 9):
                a = 20 + 140 * i''','''            for i, (dx, dh) in enumerate(((-5, .42), (5, .46), (-2, .58), (3, .66), (0, .78))):
                leaf(g, x + dx * .4, y - t * dh, (150, 30, 120, 60, 90)[i], 10, 5.5, LEAF[(2, 2, 1, 1, 1)[i]], LEAF[(3, 3, 2, 2, 2)[i]])
            for i in range(13 if ripe else 9):
                a = 20 + 140 * i''')
