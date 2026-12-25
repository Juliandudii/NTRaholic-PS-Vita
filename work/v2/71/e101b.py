import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
sub('engine/text.cpp','UnityEngine_TextGenerator_ctor(n, 0); g = n; } return g; }\nObj* UnityEngine_UI_Text_get_cachedTextGeneratorForLayout','UnityEngine_TextGenerator_ctor(n, 0); g = n; if (Gen* k = gen(n)) k->owner = n; } return g; }\nObj* UnityEngine_UI_Text_get_cachedTextGeneratorForLayout')
sub('engine/text.cpp','if (Gen* k = gen(n)) k->measure = true;','if (Gen* k = gen(n)) k->measure = true, k->owner = n;')
sub('engine/loop.cpp','LOG("scene %s: %d objects; unload %.2f s, read','LOG("scene %s: %d objects; unload %.2f s (%d unused parts removed), read')
sub('engine/loop.cpp','(int)all.size(), t1 - t0, t2 - t1','(int)all.size(), t1 - t0, gone, t2 - t1')
print('ok')
