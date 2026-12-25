import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
v='engine/vui.cpp'
sub('engine/vui.h','enum UiFont { UF_TEXT, UF_BOLD, UF_BRUSH, UF_ICON };','enum UiFont { UF_TEXT, UF_BOLD, UF_BRUSH, UF_ICON, UF_PLAIN, UF_STRONG }; extern bool ui_plain; /* TEXT and BOLD are the letters the game itself writes with, not the round ones of the menus: for everything that belongs to its windows */')
sub(v,'static UiFace uf[4] = ','bool ui_plain; static int letters_of(int font) { return ui_plain && font < 2 ? UF_PLAIN + font : font; } static UiFace uf[4] = ')
sub(v,'which = font; FT_Face f = face_of(c >= 0xf000 && c < 0xf800 ? which = UF_ICON : font); gi = f ? FT_Get_Char_Index(f, c) : 0; if (gi || which == UF_ICON) return f; for (int k : {font == UF_BOLD ? 1 : 0, 2, 3, 4, 5})','which = font; const bool icon = c >= 0xf000 && c < 0xf800; if (icon) which = UF_ICON; FT_Face f = icon ? face_of(UF_ICON) : font >= UF_PLAIN ? text_face(font - UF_PLAIN) : face_of(font); gi = f ? FT_Get_Char_Index(f, c) : 0; if (gi || icon) return f; for (int k : {font == UF_BOLD ? 1 : 0, 2, 3, 4, 5})')
sub(v,'  uint64_t key = (uint64_t)font << 60 |','  font = letters_of(font); uint64_t key = (uint64_t)font << 60 |')
sub(v,'bool hint = which < 2 && px < 40;','bool hint = (which < 2 || which == UF_PLAIN || which == UF_STRONG) && px < 40;')
sub(v,'static float advance(int font, float px, char32_t c) { if (is_icon(c)) return icon_px(c, px) + px * .06f;','static float advance(int font, float px, char32_t c) { if (is_icon(c)) return icon_px(c, px) + px * .06f; font = letters_of(font);')
m='art/make_letters.py'
sub(m,'FONTS = ["text", "bold", "brush", "icon"]','FONTS = ["text", "bold", "brush", "icon", "plain", "strong"]                # plain and strong: the letters of the game\'s own windows')
sub(m,'for phase in range(4 if font < 3 and px < 40 else 1)','for phase in range(4 if font != 3 and px < 40 else 1)')
# a third kind of page
h='engine/app.h'
sub(h,'enum { P_SOLID = 1, P_LIVE = 2, P_PHONE = 4 };','enum { P_SOLID = 1, P_LIVE = 2, P_PHONE = 4, P_NEAR = 8 };')
sub(h,'phone: it lies exactly on the phone, which needn\'t be drawn then','phone: it lies exactly on the phone, which needn\'t be drawn then; near: the view moves closer to something in the scene, without the display (g_near: how far)')
sub(h,'float page_in(PageFn f);','extern float g_near; float page_in(PageFn f);')
a='engine/app.cpp'
sub(a,'static bool own_look() { if (in_menu()) return true; for (Page& p : pages) if (!p.closing) for (PageFn f : {page_pause, page_settings, page_saves, page_controls, page_extras, page_credits, page_stats, page_log}) if (p.f == f) return true; return false; }','static bool own_page(PageFn g) { for (PageFn f : {page_pause, page_settings, page_saves, page_controls, page_extras, page_credits, page_stats, page_log}) if (g == f) return true; return false; } static bool own_look() { if (in_menu()) return true; for (Page& p : pages) if (!p.closing && own_page(p.f)) return true; return false; }')
sub(a,'drawing = &pages[i]; ui_dead = drawing != front() || covered(); float k = 1 - drawing->in; drawing->f(1 - k * k * k);','drawing = &pages[i]; ui_dead = drawing != front() || covered(); ui_plain = !in_menu() && !own_page(drawing->f); float k = 1 - drawing->in; drawing->f(1 - k * k * k);')
sub(a,'ui_dead = true; trophy_draw(); fx_draw(); draw_toasts();','ui_plain = !own_look(); ui_dead = true; trophy_draw(); fx_draw(); draw_toasts(); ui_plain = false;')
sub(a,'if (bare) { if (lens_on()) { if (!snap_taking()) { ui_dead = true; life_scene(1); ui_dead = act || covered(); } lens_draw(); } else home_draw(); if (!lens_on()) { phone_peek(); quick_peek(); } } ui_finger = false;','ui_plain = !in_menu(); if (bare) { if (lens_on()) { if (!snap_taking()) { ui_dead = true; life_scene(1); ui_dead = act || covered(); } lens_draw(); } else { if (g_near > 0) ui_push({480, 270}, 1, {0, 0}, 1 - g_near); home_draw(); if (g_near > 0) ui_pop(); } if (!lens_on()) { phone_peek(); quick_peek(); } } ui_finger = false;')
sub(a,'ui_finger = true; ui_dead = front() || covered(); home_layer(id, a); ui_finger = ui_dead = false; ui_flush(); }','ui_finger = true; ui_dead = front() || covered(); ui_plain = !in_menu(); home_layer(id, a); ui_plain = ui_finger = ui_dead = false; ui_flush(); }')
sub('engine/home.cpp','sky = g_drawn; life_scene(a); }','sky = g_drawn; life_scene(a); } if (id == L_HUD && g_near > 0) a *= 1 - g_near; if (a < .02f) return;')
