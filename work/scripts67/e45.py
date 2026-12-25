import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('art/goods.py','def sun(s, face=True, x=22, y=22, r=11):\n    for i in range(8): a = i * 45;','def sun(s, face=True, x=22, y=22, r=11, rays=range(8)):\n    for i in rays: a = i * 45;')
sub('art/goods.py','sun(s, False, 28, 15, 9); cloud(s, 18, 25, .85)','sun(s, False, 28, 15, 9, (0, 1, 2, 3, 7)); cloud(s, 18, 25, .85)  # the other rays lie behind the cloud')
