import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='art/goods.py'
sub(f,'''SMALL = dict(star=star,''','''def zed(s): s.rows(6, 8, "kkkkkkkk\\nkwwwwwwk\\nkkkkwwwk\\n..kwwwk.\\n.kwwwk..\\nkwwwkkkk\\nkwwwwwwk\\nkkkkkkkk", dict(k=PEN, w=WHITE[0]))


SMALL = dict(star=star,''')
sub(f,'puff=(puff, .4), drop=(drop, .3))','puff=(puff, .4), drop=(drop, .3), zed=(zed, .5))\nHEARTS = dict(heart=heart, heart0=lambda s: heart(s, [ASH[2]] * 3))')
sub(f,'''JOBS = {**{"ic_" + n: (lambda f=f: one(f, .5)) for n, f in SMALL.items()},''','''JOBS = {**{"ic_" + n: (lambda f=f: one(f, .5)) for n, f in SMALL.items()}, **{f"ic_{n}_b": (lambda f=f: one(f, .8)) for n, f in HEARTS.items()},''')
f='engine/skin.h'
sub(f,'bool sk_plain(); // tests','''// drawings on the grid of the game's sprites (art/goods.py, outdoors.py, props.py)
void sk_px(const char* name, float x, float y, float a = 1, Ink tint = ~0u, bool mirrored = false, float part = 1); /* at its own size around a middle, on whole pixels; part: only so much of it, from below */ V2 sk_size(const char* name); void sk_stars(float x, float y, int n, float a); /* three, n of them full; x: the middle of the first */
void sk_window(Area b, const std::string& title, float a); /* dark blue with a white edge, its title in orange */ void sk_frame(Area b, const char* name, float a, Ink tint = ~0u); /* a picture on a light square with a grey edge */ void sk_bar(Area b, float part, Ink c, float a); bool sk_turn(uint32_t id, float x, float y, bool right, float a); // turn: an arrow to the next one of something
bool sk_plain(); // tests''')
sub(f,'float a = 1, char32_t icon = 0, float px = 20); bool sk_shut','float a = 1, char32_t icon = 0, float px = 20, const char* pic = nullptr /* a drawing beside the text */); bool sk_shut')
f='engine/skin.cpp'
sub(f,'bool sk_button(uint32_t id, Area b, const std::string& text, int kind, bool usable, float a, char32_t icon, float px) {','bool sk_button(uint32_t id, Area b, const std::string& text, int kind, bool usable, float a, char32_t icon, float px, const char* pic) {')
sub(f,'ic = icon ? px * 1.5f : 0, room','ic = icon ? px * 1.5f : pic ? sk_size(pic).x + 10 : 0, room')
sub(f,'if (icon) ui_icon(icon, text.empty()','if (pic) sk_px(pic, x + sk_size(pic).x / 2, b.mid().y, a * (off ? .45f : 1)); if (icon) ui_icon(icon, text.empty()')
sub(f,'void sk_app(const char* name','''V2 sk_size(const char* name) { Sprite* s = port_sprite(name); return s && s->tex ? V2{(float)s->tex->w, (float)s->tex->h} : V2{0, 0}; }
void sk_px(const char* name, float x, float y, float a, Ink tint, bool mirrored, float part) { Sprite* s = port_sprite(name); if (!s || !s->tex) return; const float w = (float)s->tex->w, h = (float)s->tex->h; const Area b{roundf(x - w / 2), roundf(y - h / 2), w, h}; if (part >= 1) { ui_sprite(s, b, fade(tint, a), mirrored); return; } const float n = roundf(h * std::max(0.f, part)); if (n > 0) ui_sprite_in(s, b, {b.x, b.b() - n, w, n}, fade(tint, a)); }
void sk_stars(float x, float y, int n, float a) { for (int k = 0; k < 3; k++) sk_px(k < n ? "ic_star" : "ic_star0", x + k * 26, y, a); }
void sk_window(Area b, const std::string& title, float a) { sk_box(b, K_WHITE, K_NAVY, a, 9, 2.5f, .95f); if (!title.empty()) ui_text(UF_BOLD, 22, b.x + 20, b.y + 36, title, fade(K_TITLE, a)); }
void sk_frame(Area b, const char* name, float a, Ink tint) { b = {roundf(b.x), roundf(b.y), b.w, b.h}; ui_rect(b, ink(0x8F8F8F, a)); ui_rect(b.in(2), ink(0xF2F2F2, a)); if (name) sk_px(name, b.mid().x, b.mid().y, a, tint); }
void sk_bar(Area b, float part, Ink c, float a) { b = {roundf(b.x), roundf(b.y), b.w, b.h}; ui_rect(b, ink(0x120F1E, a)); const Area i = b.in(2); ui_rect(i, ink(0x4A4660, a)); const float w = roundf(i.w * clamp01(part)); if (w < 1) return; ui_rect({i.x, i.y, w, i.h}, fade(c, a)); ui_rect({i.x, i.y, w, 2}, fade(blend(c, K_WHITE, .45f), a)); ui_rect({i.x, i.b() - 2, w, 2}, fade(blend(c, K_BLACK, .28f), a)); }
bool sk_turn(uint32_t id, float x, float y, bool right, float a) { const bool f = ui_finger; ui_finger = true; const Item i = ui_item(id, {x - 24, y - 24, 48, 48}); ui_finger = f; ui_push({x, y}, 1 - .15f * i.push); sk_px("ic_arrow", x, y, a, i.held ? ink(0xFFD23F) : ~0u, right); ui_pop(); if (i.hit) ui_sound(US_MOVE); return i.hit; }
void sk_app(const char* name''')
f='engine/gfx.h'
sub(f,'struct Lens { float x = 0, y = 0, z = 1; }; extern Lens g_lens;','struct Lens { float x = 0, y = 0, z = 1; }; extern Lens g_lens; extern float g_near; /* app.cpp: a page looks at something in the scene from nearer */')
