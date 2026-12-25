P='/home/user/ntraholic-vita-port/port/'
def sub(f,a,b,n=1):
    s=open(P+f).read(); assert s.count(a)==n,(f,s.count(a),a[:80]); open(P+f,'w').write(s.replace(a,b))
sub('engine/life.h','int sky_bonus(); /* of a ride, in percent */','int sky_bonus(); /* of a ride, in percent */ void sky_scene(float a), sky_front(float a); /* the view from the balcony, and what falls in front of it */')
sub('engine/life.h','void balcony_life(float a);','void balcony_life(float a); /* small, on the railing of the game */ bool balcony_keys(uint32_t hit);')
sub('engine/home.cpp','sky = g_drawn; sky_draw(a); }','sky = g_drawn; balcony_life(a); sky_draw(a); }')
sub('engine/games.cpp','if (scene_name() == build_scenes()[3] && hit & PB_BACK) { pad_use("Go inside"); take(PB_BACK); }','if (scene_name() == build_scenes()[3]) { if (hit & PB_BACK) { pad_use("Go inside"); take(PB_BACK); } else if (hit & (PB_TRI | PB_SQUARE) && balcony_keys(hit)) take(PB_TRI | PB_SQUARE); }')
sub('art/toys.py','round(w * .46), round(h * .46)','round(w * .34), round(h * .34)')
open(P+'engine/stubs.cpp','w').write('''#include "life.h"
#define STUB(n) void n(float in) { app_screen(in, K_NAVY, K_NAVY); app_end(); if (app_home(in, K_WHITE)) page_close(); }
STUB(page_arcade) STUB(page_capsule) STUB(page_lucky) STUB(page_music)
int capsule_news() { return 0; } int lucky_news() { return 0; }
void capsule_token(int) {} void play_log() {} void music_log() {}
''')
