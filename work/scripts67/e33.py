import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
f='engine/weather.cpp'; s=open('/home/user/ntraholic-vita-port/port/'+f).read()
i=s.index('static void mist(float t, float a, float strong) {'); j=s.index('static void petals(float t, float a)')
new='''static void mist(float t, float a, bool night) { // long banks that drift along the street: like everything on the ground there one pixel down for two to the side
  for (int i = 0; i < 6; i++) { static const char* const N[] = {"bank0", "bank1", "bank2"}; const char* n = N[i % 3]; const V2 z = sk_size(n); const float W = 1200 + z.x, X = roundf((float)fmod(h3(i + 50) * W + t * (9 + 11 * h1(i + 70)), W) - z.x), Y = -470 + 165.f * i + floorf(X / 2); if (X < 960 && Y < 542 && Y + z.y > -2) sk_lay(n, X, Y, a * (night ? .3f : .42f), night ? ink(0xB0B8CE) : ~0u); } }
static void fog_ride(float t, float a) { // seen from the side: banks with round tops pass by, and a wall of fog hides what is coming
  static const float at[] = {330, 60, 150, 430}, v[] = {46, 24, 34, 120}; for (int i = 0; i < 4; i++) { const char* n = i & 1 ? "row1" : "row0"; const V2 z = sk_size(n); const float W = 1100 + z.x; sk_lay(n, 1100 - roundf((float)fmod(h3(i + 60) * W + t * v[i], W)), at[i], a * .36f); }
  for (int i = 0; i < 3; i++) sk_lay("wall", roundf(560 + 92.f * i + 9 * sinf((float)fmod(t * (.5f + .13f * i) + 2 * i, 6.2831853))), -4, a * (.33f + .03f * i)); }
'''
s=s[:i]+new+s[j:]; open('/home/user/ntraholic-vita-port/port/'+f,'w').write(s)
sub(f,'mist(ui_calm ? 0 : t, a, at == 5 ? .34f : .26f); if (at == 5) for (int i = 0; i < 8; i++) ui_rect({640 + 40.f * i, -2, 320 - 40.f * i, 544}, ink(0xD5DCEA, .15f * a)); /* who rides sees less of what is coming */ break;','if (at == 5) fog_ride(ui_calm ? 0 : t, a); /* who rides sees less of what is coming */ else mist(ui_calm ? 0 : t, a, light < 1); break;')
f='engine/home.cpp'
sub(f,'static void title_camera(float dt) { static float x0, k = 1; static int id;','float title_aside = 1; static void title_camera(float dt) { static float x0; float& k = title_aside; static int id;')
sub(f,'x0 = t->lp.x; k = 1; } k += ((page_any() ? 1.f : 0.f) - k) * (1 - expf(-dt * 5));','x0 = t->lp.x; k = 1; c->bg = {(C_INK & 255) / 255.f, (C_INK >> 8 & 255) / 255.f, (C_INK >> 16 & 255) / 255.f, 1}; /* what lies beside the picture is the menu\'s ink */ } k += ((page_any() ? 1.f : 0.f) - k) * (ui_calm ? 1 : 1 - expf(-dt * 5));')
f='engine/pages.cpp'
sub(f,'static float rowGlow; static int rowNo;','void title_ink() { extern float title_aside; const float k = title_aside; if (!page_any() && k > .002f) ink_panel(75 + 255 * k, std::min(1.f, 6 * k)); } // the menu has gone: its ink leaves together with the picture, which glides back to its place\nstatic float rowGlow; static int rowNo;')
f='engine/app.cpp'
sub(f,'ui_plain = !in_menu(); if (bare) { if (lens_on())','ui_plain = !in_menu(); if (in_menu()) title_ink(); if (bare) { if (lens_on())')
sub(f,'bool low = !solid && !slots && g_frame - hudAt < 3; /* in the room they stay clear of the strip and the corner buttons, on a page they cover the clock */ float mid = phone ? 300 : 440, y = low ? phone ? 500 : 520 : 14;','bool low = !solid && !slots && g_frame - hudAt < 3; const bool side = low && !phone && scene_name() == build_scenes()[3]; low &= !side; /* in the room they stay clear of the strip and the corner buttons, on the balcony of boxes and cat, on a page they cover the clock */ float mid = phone ? 300 : 440, y = low ? phone ? 500 : 520 : side ? 44 : 14;')
sub(f,'bx = solid ? (own ? 944 : 880) /* beside the button that closes the page */ - bw :','bx = side ? 944 - bw : solid ? (own ? 944 : 880) /* beside the button that closes the page */ - bw :')
sub('engine/app.h','void page_title(float','void title_ink(), page_title(float')
