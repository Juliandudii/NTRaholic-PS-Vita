import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
W='engine/weather.cpp'
# the street stands in front of its surroundings and has its own fog on top: behind it only the distance gets a little paler, and no second layer of veils
sub(W,'case SKY_FOG: { const Ink c = fog_ink(at); house.look(e, u); haze(c, .5f * a, .26f * a); mist(e, ui_calm ? 0 : t, c, a * .36f, true); break; }','case SKY_FOG: { const Ink c = fog_ink(at); if (at == 1) { ui_fade({0, -2, 960, 544}, fade(c, .24f * a), fade(c, 0)); break; } /* the rest of it lies over the whole street, see sky_front */ house.look(e, u); haze(c, .5f * a, .26f * a); mist(e, ui_calm ? 0 : t, c, a * .36f, true); break; }')
