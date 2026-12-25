import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('engine/home.h','L_RIDE, L_WAY, L_LAND };','L_RIDE, L_WAY };')
sub('engine/land.h','#include "gfx.h"\n','#include "gfx.h"\nenum { L_LAND = 20 }; // where it is drawn: a number for GameObject::veil, like those in home.h\n')
sub('engine/render.cpp','#include "land.h"\n#include "home.h"','#include "land.h"')
sub('engine/render.cpp','void render_frame() {\n  coverAt = 0;','void render_frame() {\n  land_hold(); coverAt = 0;')
