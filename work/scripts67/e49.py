import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
f='engine/weather.cpp'
sub(f,'static float thin(const Eye& e, float own, float power) { return clamp01((powf(std::min(1.f, e.k), power) * 1.15f - own) / .15f); } // from further away more of the place is seen, so only some of them are drawn','static float share(const Eye& e, float power) { return powf(std::min(1.f, e.k), power) * 1.15f; } static float thin(float all, float own) { return clamp01((all - own) / .15f); } // from further away more of the place is seen, so only this share of them is drawn')
sub(f,'const double W = 1160, H = 620; const int parts','const double W = 1160, H = 620; const float all = share(e, 1.2f); const int parts')
sub(f,'const float s = a * thin(e, h1(i + 200), 1.2f) * (g > 1 ? 1 : 1.4f);','const float s = a * thin(all, h1(i + 200)) * (g > 1 ? 1 : 1.4f);')
sub(f,'const float s = a * thin(e, h1(i + 300), 1.2f); if (s <= 0) continue; const double k','const float s = a * thin(all, h1(i + 300)); if (s <= 0) continue; const double k')
sub(f,'static const char* const N[] = {"petal0", "petal1", "petal0", "petal1", "petalb0", "petalb1"}; for (int kind','const float all = share(e, 1); static const char* const N[] = {"petal0", "petal1", "petal0", "petal1", "petalb0", "petalb1"}; for (int kind')
sub(f,'v = thin(e, h1(i + 130), 1);','v = thin(all, h1(i + 130));')
sub('vita/CMakeLists.txt','VERSION 03.00','VERSION 03.01')
