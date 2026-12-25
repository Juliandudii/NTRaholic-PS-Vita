# e72: what the corrections of the original's faults need from the translator
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('il2c/rules.txt','ask flappy_bird_control::OnTriggerEnter2D = ride_hit\n','''ask flappy_bird_control::OnTriggerEnter2D = ride_hit
# faults of the original that players ran into (engine/fixes.cpp)
ask scene_manager::auto_save = day_saved
ask ryoukan_story_trigger::Update = trip_event
ask enemy_ai::Update = foe_moves
ask enemy_shoot::CreateEnemeyBullet = foe_shoots
''')
s=open('/home/user/ntraholic-vita-port/port/il2c/exports.txt').read()
if not s.endswith('\n'): s+='\n'
s+='''type sound_manager_flappy_bird
method sound_manager_flappy_bird::success
type notice_check
type passenger_script
type ryoukan_story_trigger
method ryoukan_manager::storying
type story_selecter
method story_selecter::select_story
type enemy_ai
type enemy_shoot
type real_player_controlller
type game_manager_shooting_game
'''
open('/home/user/ntraholic-vita-port/port/il2c/exports.txt','w').write(s)
