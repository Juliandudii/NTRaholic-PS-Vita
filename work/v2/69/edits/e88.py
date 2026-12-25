# e88: the distance over which the haze thins out is meant in pixels of the painted world (5/6 of a pixel of the view each), not in units of the scene
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('engine/weather.cpp','reach = 620 * u * e.k;','reach = 360 * e.k;')
