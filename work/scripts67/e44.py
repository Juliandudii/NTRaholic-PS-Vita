import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('engine/weather.cpp','All of it lies on a grid of two pixels, coarser when the view is near','All of it lies on a grid of two pixels, of one from far away')
sub('engine/weather.cpp','const float g = std::max(1.f, roundf(2 * e.k));','const float g = e.k < .7f ? 1 : 2;')
sub('engine/balcony.cpp','bool balcony_bare(float x) { return (x < 380','bool balcony_bare(float x) { for (int i = 0; i < 3; i++) if (crop(i) && x > AT[i] - 8 && x < AT[i] + 94) return false; return (x < 380')
