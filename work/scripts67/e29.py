import sys,re; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
P='/home/user/ntraholic-vita-port/port/'
f=P+'engine/phone.cpp'; s=open(f).read()
# the wallpaper version of an app's page and the arrow at its lower edge: nobody uses them any more
i=s.index('// An app of the port in the phone: it grows out of its tile;'); j=s.index('static bool growing, rising;',i); s=s[:i]+'// An app of the port in the phone: it grows out of its tile; without the phone\'s home screen below it (the weather sign opens one like that) it comes up with the phone. What stands in the phone is drawn between app_screen and app_end\n'+s[j:]
i=s.index('static bool growing, rising; Area app_wall(float in)'); j=s.index('Area app_screen(float in, Ink top, Ink low)',i); s=s[:i]+'static bool growing, rising;\n'+s[j:]
i=s.index('bool app_home(float in, Ink c) {'); j=s.index('\n',i); s=s[:i]+s[j+1:]
# the saves: the same page as every other app, the game's own pink rows on it
o='// ---- saves, as the pink list on the phone; what the chosen one holds is beside it'; assert s.count(o)==1; s=s.replace(o,'// ---- saves: the game\'s own pink rows in the phone; what the chosen one holds is beside it')
o='sk_back(.35f, in); Area s = app_wall(in); ui_text2(UF_BOLD, 26, s.mid().x, s.y + 34, saving ? "Save" : "Load", K_WHITE, ink(0x1A0710, .8f), MID); static const int order[]'; assert s.count(o)==1; s=s.replace(o,'const Ink ground = ink(0xFBE9F0); sk_back(.45f, in); const Area s = app_screen(in, ground, ground); static const int order[]')
o='Area v{s.x, s.y + 48, s.w - 10, s.h - 48 - 44};'; assert s.count(o)==1; s=s.replace(o,'const Area v{s.x, s.y + 54, s.w - 8, s.h - 54};')
o='count * rh + 4, fade(K_WHITE, .55f), 2);'; assert s.count(o)==1; s=s.replace(o,'count * rh + 10, ink(0xB0607F, .7f), 2);')
o='Area b{v.x + 9, v.y + 3 + (k - from) * rh - at, v.w - 14, rh - 8};'; assert s.count(o)==1; s=s.replace(o,'const Area b{v.x + 9, v.y + 9 + (k - from) * rh - at, v.w - 14, rh - 8};')
o='ui_cut_ring({b.x - 2, b.y - 2, b.w + 4, b.h + 4}, 9, 3, fade(K_WHITE, on));'; assert s.count(o)==1; s=s.replace(o,'ui_cut_ring({b.x - 3, b.y - 3, b.w + 6, b.h + 6}, 9, 3, fade(K_ROSE, on));')
o='const bool leave = app_home(1, K_WHITE); app_end(); bool f = ui_finger; if (leave) page_close();'; assert s.count(o)==1; s=s.replace(o,'if (app_head(saving ? "Save" : "Load", ink(0xD96A95))) page_close(); const bool f = ui_finger;')
o='ui_text(UF_BOLD, 23, p.x, y, q.used ? day_line(q.day, q.time) : slot_name(sel), fade(K_WHITE, in), LEFT, p.w);'; assert s.count(o)==1; s=s.replace(o,'ui_text(UF_BOLD, 22, p.x, y, q.used ? day_line(q.day, q.time) : slot_name(sel), fade(K_TITLE, in), LEFT, p.w);')
open(f,'w').write(s)
sub('engine/life.h','Area app_screen(float in, Ink top, Ink low); Area app_wall(float in); void app_end(); bool app_home(float in, Ink c); Area app_page(float in);','Area app_screen(float in, Ink top, Ink low); void app_end(); Area app_page(float in);')
# a sign for a size that changes: no page uses it any more
f=P+'engine/vui.cpp'; s=open(f).read(); i=s.index('void ui_icon_at('); j=s.index('\n',i); s=s[:i]+s[j+1:]; open(f,'w').write(s)
f=P+'engine/vui.h'; s=open(f).read(); i=s.index('void ui_icon_at('); j=s.index('\n',i); k=s.rfind('\n',0,i); print(repr(s[k+1:i][-160:])); s=s[:i].rstrip(' ')+('' if s[k+1:i].strip()=='' else '\n')+s[j+1:]; open(f,'w').write(s)
# at night the sky is clear, not sunny
sub('engine/life.h','const char* sky_name(int sky);','const char* sky_name(int sky, bool night = false);')
sub('engine/weather.cpp','const char* sky_name(int s) { return NAMES[s]; }','const char* sky_name(int s, bool night) { return s == SKY_SUN && night ? "Clear" : NAMES[s]; }')
sub('engine/weather.cpp','sky_name(k), K_WHITE, 1, RIGHT);','sky_name(k, night), K_WHITE, 1, RIGHT);')
sub('engine/life.cpp','std::string m = sky_name(sky_at(reportDay, i));','std::string m = sky_name(sky_at(reportDay, i), i == 3);')
# signs
sub('engine/skin.cpp','{I_SOUND, "ic_sound", "ic_sound_l", true},','{I_SOUND, "ic_sound", "ic_sound_l", true}, {I_MUTE, "ic_mute", "ic_mute_l", true},')
sub('engine/skin.cpp','for (const Drawn& d : D) if (d.i == i) { sk_px(','if (i == I_LOCK && px > 44) { sk_px("ic_lock_x", x, y, (c >> 24) / 255.f); return true; } for (const Drawn& d : D) if (d.i == i) { sk_px(')
# the robot of the simulated console names a key that it doesn't know
f=P+'sim/simbot.cpp'; s=open(f).read(); i=s.index('static unsigned button(std::string k) {'); j=s.index('\n',i); print(s[i:j][-120:])
