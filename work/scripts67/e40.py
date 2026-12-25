import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
import re
g=open('/home/user/ntraholic-vita-port/port/engine/gfx.h').read(); m=re.search(r'Sprite\* port_sprite\(const char\* name\);',g); assert m and g.count(m.group(0))==1
sub('engine/gfx.h',m.group(0),m.group(0)+' Sprite* scene_sprite(const char* name, float k, float& own); /* a drawing that stands in a scene, for k times the view the scene starts with; own: the size it was made for */')
sub('engine/balcony.cpp','''static const char* const END[] = {"_2", "", "_3", "_4", "_5"}; static constexpr float OWN[] = {2 * ART, ART, ART * 2 / 3, ART * 4 / 9, ART * 8 / 27}; Put p; p.u = unit(); int i = p.u > 1.05f ? 0 : 1; while (i && i < 4 && p.u < OWN[i + 1] * 1.04f) i++; /* the smallest one that is large enough */ auto size = [&](int k) { char n[40]; snprintf(n, sizeof n, "%s%s", name, END[k]); return port_sprite(n); };
  const float own = OWN[i]; const Pin* pin = pin_of(name); p.s = size(i); if (!pin || !p.s || !p.s->tex) return {}; if (!g_near) for (int k : {i - 1, i + 1}) if (k >= 0 && k < 5) if (Sprite* q = size(k)) tex_soon(q->tex, nullptr); /* they are there when the view moves */''',
'''Put p; p.u = unit(); float own; const Pin* pin = pin_of(name); p.s = scene_sprite(name, rail.k, own); own *= ART; if (!pin || !p.s || !p.s->tex) return {};''')
f='engine/weather.cpp'; s=open('/home/user/ntraholic-vita-port/port/'+f).read()
a=s.index('static void rain(float t, float a, float wind'); b=s.index('static void fog_ride('); c=s.index('static void petals(float t'); d=s.index('static int place()'); e0=s.index('// ---- in the open: over the picture of the game, below the display')
rain='''static void rain(const Eye& e, int at, double t, float a, float wind, int n) { // streaks: long and quick in front, short and slow behind. All of it lies on a grid of two pixels, coarser when the view is near
  static std::vector<V2> p; static std::vector<Ink> c; static std::vector<uint16_t> x; p.clear(); c.clear(); x.clear(); const float g = std::max(1.f, roundf(2 * e.k)); auto dot = [&](float X, float Y, float w, float h, Ink k) { X = roundf(X / g) * g; Y = roundf(Y / g) * g; const uint16_t o = (uint16_t)p.size(); p.push_back({X, Y}); p.push_back({X + w, Y}); p.push_back({X + w, Y + h}); p.push_back({X, Y + h}); for (int i = 0; i < 4; i++) c.push_back(k); for (int i : {0, 1, 2, 2, 3, 0}) x.push_back((uint16_t)(o + i)); };
  const double W = 1160, H = 620; const int parts = e.k > .7f ? 3 : 2; for (int i = 0; i < n; i++) { const float s = a * thin(e, h1(i + 200), 1.5f); if (s <= 0) continue; const bool front = i < n / 3; const float d = front ? 1.f : .55f + .25f * h3(i), len = (front ? 42.f : 24.f) / parts; const double fall = h1(i) * H + t * 1250 * d; // how far it has fallen; the wind takes it along
    each(e, (float)fmod(h2(i) * W + fall * wind, W), (float)fmod(fall, H), (float)W, (float)H, 45, [&](V2 q) { for (int k = 0; k < parts; k++) { const float up = 2.f * k / (parts - 1); dot(q.x + wind * len * e.k * k, q.y + len * e.k * k, front && k == parts - 1 ? 2 * g : g, std::max(g, len * e.k), ink(0xDCEBFF, s * (front ? .2f + .12f * up : .13f + .07f * up))); } }); }
  // where it lands: a flat ring, because the ground is seen from above, and three drops that jump up. In the street that is everywhere, on the balcony the railing
  auto splash = [&](V2 q, float u, float s) { const float r = (2 + 7 * u) * e.k, up = 15 * u * (1 - u) * e.k * 1.6f; const Ink k = ink(0xE8F2FF, (1 - u) * .5f * s), l = ink(0xE8F2FF, (1 - u) * .28f * s); dot(q.x - r, q.y, g, g, l); dot(q.x + r, q.y, g, g, l); if (r > 2 * g) { dot(q.x - r / 2, q.y - r / 2, r, g, l); dot(q.x - r / 2, q.y + r / 2, r, g, l); } dot(q.x - r * .6f, q.y - up, g, g, k); dot(q.x + r * .7f, q.y - up * .8f, g, g, k); dot(q.x, q.y - up * 1.5f, g, g, k); };
  if (at != 5) for (int i = 0; i < (at == 1 ? n / 3 : 20); i++) { const float s = a * thin(e, h1(i + 300), 1.5f); if (s <= 0) continue; const double k = t * (1.7f + h3(i)) + h1(i); const float u = (float)fmod(k, 1); const uint32_t turn = (uint32_t)k; const float X = part(life_mix((uint32_t)i, turn, 8)), Y = part(life_mix((uint32_t)i, turn, 9)); if (at == 1) each(e, X * (float)W, Y * (float)H, (float)W, (float)H, 12, [&](V2 q) { splash(q, u, s); }); else { const float x0 = 22 + X * 1400; const V2 q = e.at(x0 - 96.7f + 3.8f, .5f * x0 + 111 + 13 * Y); splash(q, u, s); } }
  ui_mesh(p.data(), c.data(), (int)p.size(), x.data(), (int)x.size()); }
static void mist(Eye e, double t, float a, bool night) { // long banks that drift along the street: like everything on the ground there one pixel down for two to the side. Nobody knows how large a cloud is, so they shrink less than the place
  static const char* const N[] = {"bank0", "bank1", "bank2"}; const float k = std::max(.5f, std::min(1.5f, e.k)); e.x *= e.k / k; e.y *= e.k / k; e.k = k; const float w = 480 / k, h = 272 / k;
  for (int i : {0, 3, 1, 4, 2, 5}) { Sprite* s = port_sprite(N[i % 3]); if (!s || !s->tex) continue; const V2 z{(float)s->tex->w, (float)s->tex->h}; const float W = 960 + z.x, X = (float)fmod(h3(i + 50) * W + t * (9 + 11 * h1(i + 70)), W), C = -470 + 165.f * i; const Ink c = fade(night ? ink(0xB0B8CE) : ~0u, a * (night ? .3f : .42f));
    for (float x = X + W * ceilf((e.x - w - z.x - X) / W); x < e.x + w; x += W) for (float y = C + 990 * ceilf((e.y - h - z.y - x / 2 - C) / 990); y + x / 2 < e.y + h; y += 990) { const V2 q = e.at(x, y + x / 2); ui_sprite(s, {roundf(q.x), roundf(q.y), z.x * k, z.y * k}, c); } } }
'''
petals='''static void petals(const Eye& e, double t, float a) { // they drift through the scene, some nearer than others
  static const char* const N[] = {"petal0", "petal1"}; for (int kind = 0; kind < 4; kind++) { const bool near = kind > 1; float own; const float size = (near ? 1 : .7f) * e.k; Sprite* s = scene_sprite(N[kind & 1], size, own); if (!s || !s->tex) continue; const float u = size / own, w = (float)s->tex->w * u, h = (float)s->tex->h * u; // one drawing after the other: that is one order for the graphics chip each
    for (int i = 0; i < 24; i++) { const float z = .6f + .6f * h3(i + 90), v = thin(e, h1(i + 130), 1); if ((z > .85f) != near || ((int)(t * 2.2 + i) & 1) != (kind & 1) || v <= 0) continue; const float W = 1040 + 97.f * (i % 3), H = 620 + 71.f * (i % 4); const Ink c = fade(near ? ~0u : ink(0xE6C8D8), a * v); const bool m = (int)(t * 1.1 + i * .5) & 1;
      each(e, (float)fmod(h2(i + 90) * W + t * 62 * z, W) + 26 * sinf((float)fmod(t * 1.1 + i, 6.2831853)), (float)fmod(h1(i + 90) * H + t * 34 * z, H), W, H, 45, [&](V2 q) { ui_sprite(s, {roundf(q.x - w / 2), roundf(q.y - h / 2), w, h}, c, m); }); } } }
'''
head='''// ---- in the open: over the picture of the game, below the display. The weather belongs to the place: it moves, grows and shrinks with the camera
namespace { struct Eye { float k = 1, x = 480, y = 270; V2 at(float X, float Y) const { return {480 + (X - x) * k, 270 + (Y - y) * k}; } }; } // x, y: the middle of what is seen, in pixels of the view the place starts with; k: how much larger than there everything is
static Eye eye(int place) {
  Eye e; Camera* c = place == 5 ? nullptr : main_camera(); if (!c || c->size < .01f) return e; const float half = place == 1 ? 4.f : 3.24f, u = 270 / half; const V3 p = c->go->tr->world().t; e.k = half / c->size; e.x = p.x * u; e.y = -p.y * u;
  if (const Lens& l = g_lens; l.z != 1) { e.x += l.x * 480 / e.k; e.y -= l.y * 270 / e.k; e.k *= l.z; } return e; }
template <class F> static void each(const Eye& e, float X, float Y, float W, float H, float edge, F f) { // a thing that comes again every W to the side and every H down: all of them that can be seen
  const float w = 480 / e.k + edge, h = 272 / e.k + edge; for (float y = Y + H * ceilf((e.y - h - Y) / H); y < e.y + h; y += H) for (float x = X + W * ceilf((e.x - w - X) / W); x < e.x + w; x += W) f(e.at(x, y)); }
static float thin(const Eye& e, float own, float power) { return clamp01((powf(std::min(1.f, e.k), power) * 1.15f - own) / .15f); } // from further away more of the place is seen, so only some of them are drawn
'''
s=s[:e0]+head+s[e0:].split('\n',1)[1]
a=s.index('static void rain(float t, float a, float wind'); b=s.index('static void fog_ride('); s=s[:a]+rain+s[b:]
c=s.index('static void petals(float t'); d=s.index('static int place()'); s=s[:c]+petals+s[d:]
def one(x,y):
    global s
    assert s.count(x)==1,(s.count(x),x[:80]); s=s.replace(x,y)
one('const float t = (float)fmod(ui_in.now, 3600), light = at == 1 || life_time() >= 2 ? .75f : 1; switch (k) {','const double t = fmod(ui_in.now, 3600); const float light = at == 1 || life_time() >= 2 ? .75f : 1; const Eye e = eye(at); switch (k) {')
one('if (!ui_calm) petals(t, a * light); break;','if (!ui_calm) petals(e, t, a * light); break;')
one('if (at == 5) fog_ride(ui_calm ? 0 : t, a);','if (at == 5) fog_ride(ui_calm ? 0 : (float)t, a);')
one('else mist(ui_calm ? 0 : t, a, light < 1); break;','else mist(e, ui_calm ? 0 : t, a, light < 1); break;')
one('if (!ui_calm) rain(t, a, at == 5 ? -.45f : -.12f, 84, at == 5 ? 0 : at == 1 ? 400 : 470); break;','if (!ui_calm) rain(e, at, t, a, at == 5 ? -.45f : -.12f, 84); break;')
one('if (!ui_calm) rain(t, a, at == 5 ? -.62f : -.34f, 128, at == 5 ? 0 : at == 1 ? 400 : 470);','if (!ui_calm) rain(e, at, t, a, at == 5 ? -.62f : -.34f, 128);')
one('sk_px((int)(t * 2 + i) & 1 ? "fx_petal0" : "fx_petal1", b.x','sk_px((int)(t * 2 + i) & 1 ? "petal0_4" : "petal1_4", b.x')
open('/home/user/ntraholic-vita-port/port/'+f,'w').write(s)
