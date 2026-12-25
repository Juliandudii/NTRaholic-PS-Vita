import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('engine/loop.cpp','scene_switch(); real = 1.f / 60; }\n  g_frame++; g_woken = 0; T_.udt','scene_switch(); real = 1.f / 60; g_woken = 0; }\n  g_frame++; T_.udt')
sub('engine/loop.cpp','if (!full && !tex_ahead_busy() && !l2d_ahead()) anim_ahead(); } }','if (!full && !tex_ahead_busy() && !l2d_ahead()) anim_ahead(); } g_woken = 0; /* what a finger switches on before the next picture counts for that one */ }')
