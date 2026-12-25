import sys
sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('engine/home.cpp','(id == L_HUD || id == L_RIDE || id == L_LEAVE) && sky != g_drawn','(id == L_HUD || id == L_SPA || id == L_RIDE || id == L_LEAVE) && sky != g_drawn')
