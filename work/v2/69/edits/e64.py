import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
# ---- the drawing tool: open ground and the outline of the house
B='art/block.py'
sub(B,'''if __name__ == "__main__":
    import sys, time''','''def outline(home):
    """What the house hides of the things behind it, in upright strips from left to right: where each begins and ends, and the two lines (each through two points) between which it lies. The last value: a point on the
    foot of its front, what lies further towards the street is never hidden."""
    front = ((X0, YF, 0), (X1, YF, 0)); end = ((X1, YF, 0), (X1, YB, 0)); a = lambda p: (p[0] - p[1]) * 1.93
    if home: h = FLOOR - 8.5; left, back = ((X0, YF, h), (X0, YB, h)), ((X0, YB, h), (X1, YB, h)); return [(a(left[0]), a(left[1]), left, front), (a(back[0]), a(front[1]), back, front), (a(end[0]), a(end[1]), back, end)], front[0]
    o = 30; h = ROOF + 2; x0, x1, y0, y1 = X0 - o, X1 + o, YB - o, YF + o; left, back = ((x0, y1, h), (x0, y0, h)), ((x0, y0, h), (x1, y0, h)); eave, side_ = ((x0, y1, h - 9), (x1, y1, h - 9)), ((x1, y1, h - 9), (x1, y0, h - 9))
    return [(a(left[0]), a(front[0]), left, eave), (a(front[0]), a(left[1]), left, front), (a(left[1]), a(front[1]), back, front), (a(end[0]), a(end[1]), back, end), (a(end[1]), a(back[1]), back, side_)], front[0]


if __name__ == "__main__":
    import sys, time''')
M='art/make_land.py'
sub(M,"near, far, sizes, looks=4):\n        self.scene, self.paint, self.tones, self.painted, self.middle, self.at, self.unit, self.near, self.far, self.sizes, self.looks = scene, paint, tones, painted, middle, at, unit, near, far, sizes, looks",
"near, far, sizes, looks=4, outline=None):\n        self.scene, self.paint, self.tones, self.painted, self.middle, self.at, self.unit, self.near, self.far, self.sizes, self.looks, self.outline = scene, paint, tones, painted, middle, at, unit, near, far, sizes, looks, outline")
sub(M,"""def density(world, size):""","""GROUND = set("lawn lawn_l lawn_d sand sand_d road road_l road_d line walk walk_d kerb kerb_d con con_d soil gravel gravel_l gravel_d pave pave_l pave_d water water_l water_d".split()); CELL = 16


def ground(px, t, rim):
    \"\"\"Where rain can land: one bit for CELL x CELL world pixels, set if hardly anything stands there.\"\"\"
    ok = np.array([re.sub(r"_[s1-6]$", "", n.split("@")[0]) in GROUND for n in t.names]); m = ok[px[rim:-rim, rim:-rim]]; h, w = m.shape[0] // CELL, m.shape[1] // CELL
    share = m[:h * CELL, :w * CELL].reshape(h, CELL, w, CELL).mean((1, 3)); return share > .85


def strips(world):
    if not world.outline:
        return [], -1e9
    at = lambda p: ((p[0] - p[1]) * land.ALONG, (p[0] + p[1]) * land.DOWN - (p[2] - 300) * land.UP); s, foot = world.outline(); out = []
    for x0, x1, top, low in s:
        v = [x0, x1]
        for a, b in (map(at, top), map(at, low)): v += [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for x in (x0, x1)]
        out.append(v)
    f = at(foot); return out, f[1] - f[0] / 2


def density(world, size):""")
sub(M,"import os\nimport struct","import os\nimport re\nimport struct")
sub(M,"    return world, out, (flat * 4)[:4]\n","    return world, out, (flat * 4)[:4], ground(px, t, rim)\n")
sub(M,"block.tones, (-1458, -2430, 4860, 1944), (-139, -1367, 3424, 926), (-16.889, -3.467), .015, 1.5, 18, (0, 1, 2, 3, 4)),","block.tones, (-1458, -2430, 4860, 1944), (-139, -1367, 3424, 926), (-16.889, -3.467), .015, 1.5, 18, (0, 1, 2, 3, 4), outline=lambda: block.outline(True)),")
sub(M,"(-6.92, -.445), .01, 1.5, 18, (0, 1, 2, 3, 4, 5))]","(-6.92, -.445), .01, 1.5, 18, (0, 1, 2, 3, 4, 5), outline=lambda: block.outline(False))]")
sub(M,"""head = b"LAND" + struct.pack("<II", 1, len(done)); cells = []; at = 0; body = b\"\" ""","""cells = []; at = 0; body = b""; bits = b"" """)
sub(M,"    for w, sizes, flat in done:\n","    for w, sizes, flat, open_ in done:\n")
sub(M,"cells.append(c.reshape(-1)); at += c.size\n    info = head + body + np.concatenate(cells).astype(\"<u2\").tobytes();","cells.append(c.reshape(-1)); at += c.size\n        house, foot = strips(w); body += struct.pack(\"<fI\", foot, len(house)) + b\"\".join(struct.pack(\"<6f\", *v) for v in house) + struct.pack(\"<IIII\", CELL, open_.shape[1], open_.shape[0], len(bits) * 8); bits += np.packbits(open_.reshape(-1), bitorder=\"little\").tobytes()\n    info = b\"LAND\" + struct.pack(\"<III\", 2, len(done), at) + body + np.concatenate(cells).astype(\"<u2\").tobytes() + bits;")
# ---- the engine
H='engine/land.h'
sub(H,"bool land_middle(float half, V2& lo, V2& hi);","struct LandStrip { float x0, x1, top0, top1, low0, low1; }; const std::vector<LandStrip>& land_house(float& foot); /* what the house hides of the things behind it, in upright strips of the scene; foot: height of the line along the foot of its front at x = 0, it goes down by one for two to the right */ bool land_bare(V2 at); /* open ground, where rain lands */ void app_land(float alpha); // app.cpp: the weather between the surroundings and the rooms\nbool land_middle(float half, V2& lo, V2& hi);")
C='engine/land.cpp'
sub(C,"uint32_t flat[4]; std::vector<Size> sizes; }; }","uint32_t flat[4]; std::vector<Size> sizes; float foot; std::vector<LandStrip> house; uint32_t gk, gw, gh, gat; /* open ground: a bit for gk x gk pixels */ }; }")
sub(C,"static std::vector<uint16_t> cells;","static std::vector<uint16_t> cells; static std::vector<uint8_t> bare;")
sub(C,"if (num() != 1) return false; const uint32_t n = num();","if (num() != 2) return false; const uint32_t n = num(), all = num();")
sub(C,"l.sizes.push_back(s); } lands.push_back(std::move(l)); }\n  cells.resize((d.size() - at) / 2); get(cells.data(), cells.size() * 2); for (Land& l : lands) for (Size& s : l.sizes) ok &= (size_t)s.at + (size_t)s.w * s.h <= cells.size(); if (!ok) lands.clear(); return ok; }",
"l.sizes.push_back(s); }\n    get(&l.foot, 4); l.foot = l.ay - l.foot * l.unit + l.ax / 2; for (uint32_t k = num(); ok && k; k--) { LandStrip s; get(&s, sizeof s); for (float* x : {&s.x0, &s.x1}) *x = l.ax + *x * l.unit; for (float* y : {&s.top0, &s.top1, &s.low0, &s.low1}) *y = l.ay - *y * l.unit; l.house.push_back(s); } get(&l.gk, 16); lands.push_back(std::move(l)); }\n  if (ok) cells.resize(all); get(cells.data(), cells.size() * 2); if (ok) bare.assign(d.begin() + (long)at, d.end()); for (Land& l : lands) { for (Size& s : l.sizes) ok &= (size_t)s.at + (size_t)s.w * s.h <= cells.size(); ok &= l.gk && ((size_t)l.gat + (size_t)l.gw * l.gh + 7) / 8 <= bare.size(); } if (!ok) lands.clear(); return ok; }\nconst std::vector<LandStrip>& land_house(float& foot) { static const std::vector<LandStrip> none; foot = land ? land->foot : 0; return land ? land->house : none; }\nbool land_bare(V2 p) { if (!land) return false; const float x = ((p.x - land->ax) / land->unit - land->world[0]) / land->gk, y = ((land->ay - p.y) / land->unit - land->world[1]) / land->gk; if (x < 0 || y < 0 || x >= land->gw || y >= land->gh) return false; const size_t i = land->gat + (size_t)y * land->gw + (size_t)x; return bare[i / 8] >> (i % 8) & 1; }")
R='engine/render.cpp'
sub(R,"if (r->layer == L_LAND) { draw_land(v, r->inherit); continue; }","if (r->layer == L_LAND) { draw_land(v, r->inherit); app_land(r->inherit); continue; }")
A='engine/app.cpp'
sub(A,"void app_life() {","void app_land(float a) { if (!g_ownUi) return; ui_dead = true; sky_land(a); ui_dead = false; ui_flush(); }\nvoid app_life() {")
sub('engine/life.h',"int sky_at(int day, int time); int sky_now();","int sky_at(int day, int time); int sky_now(); void sky_land(float a);")
W='engine/weather.cpp'
sub(W,'#include "walk.h"\n','#include "walk.h"\n#include "land.h"\n#include "app.h"\n')
sub(W,"const float half = place == 1 ? 4.f : 3.24f,","const float half = place == 1 ? 4.f : place == 2 ? 4.86f : 3.24f,")
s=open('/home/user/ntraholic-vita-port/port/'+W).read()
i=s.index("static void rain(const Eye& e, int at"); j=s.index("static void mist(const Eye& from"); k=s.index("static void mist_garden("); l=s.index("static void fog_ride(")
rain='''namespace { struct Dots { // small upright rectangles on a grid of two pixels, of one from far away: streaks and splashes of the rain
  std::vector<V2> p; std::vector<Ink> c; std::vector<uint16_t> x; float g = 2; void begin(const Eye& e) { p.clear(); c.clear(); x.clear(); g = e.k < .7f ? 1 : 2; } void show() { if (!x.empty()) ui_mesh(p.data(), c.data(), (int)p.size(), x.data(), (int)x.size()); }
  void dot(float X, float Y, float w, float h, Ink k) { X = roundf(X / g) * g; Y = roundf(Y / g) * g; const uint16_t o = (uint16_t)p.size(); p.push_back({X, Y}); p.push_back({X + w, Y}); p.push_back({X + w, Y + h}); p.push_back({X, Y + h}); for (int i = 0; i < 4; i++) c.push_back(k); for (int i : {0, 1, 2, 2, 3, 0}) x.push_back((uint16_t)(o + i)); }
  void splash(V2 q, float K, float u, float s) { // where a drop lands: a flat ring, because the ground is seen from above, and three drops that jump up
    const float r = (2 + 7 * u) * K, up = 15 * u * (1 - u) * K * 1.6f; const Ink k = ink(0xE8F2FF, (1 - u) * .5f * s), l = ink(0xE8F2FF, (1 - u) * .28f * s); dot(q.x - r, q.y, g, g, l); dot(q.x + r, q.y, g, g, l); if (r > 2 * g) { dot(q.x - r / 2, q.y - r / 2, r, g, l); dot(q.x - r / 2, q.y + r / 2, r, g, l); } dot(q.x - r * .6f, q.y - up, g, g, k); dot(q.x + r * .7f, q.y - up * .8f, g, g, k); dot(q.x, q.y - up * 1.5f, g, g, k); } }; }
static void streaks(Dots& D, const Eye& e, double t, float a, float wind, int n) { // long and quick in front, short and slow behind
  const double W = 1160, H = 620; const float g = D.g, all = share(e, 1.2f); const int parts = e.k > .7f ? 3 : 2; for (int i = 0; i < n; i++) { const float s = a * thin(all, h1(i + 200)) * (g > 1 ? 1 : 1.4f); if (s <= 0) continue; const bool front = i < n / 3; const float d = front ? 1.f : .55f + .25f * h3(i), len = (front ? 42.f : 24.f) / parts; const double fall = h1(i) * H + t * 1250 * d; // how far it has fallen; the wind takes it along
    each(e, (float)fmod(h2(i) * W + fall * wind, W), (float)fmod(fall, H), (float)W, (float)H, 45, [&](V2 q) { for (int k = 0; k < parts; k++) { const float up = 2.f * k / (parts - 1); D.dot(q.x + wind * len * e.k * k, q.y + len * e.k * k, front && k == parts - 1 ? 2 * g : g, std::max(g, len * e.k), ink(0xDCEBFF, s * (front ? .2f + .12f * up : .13f + .07f * up))); } }); } }
template <class F> static void drops(Dots& D, const Eye& e, double t, float a, int n, F open) { // they land wherever the ground is open. open: asked with a place in pixels of the view the place starts with
  static struct { V2 p; double from = -1; float life = 0; bool on = false; } all[64]; static uint32_t no; const int m = std::min(64, (int)(n * (e.k < .7f ? 1.6f : 1))); for (int i = 0; i < m; i++) { auto& s = all[i]; if (t < s.from || t > s.from + s.life) { // the next one, somewhere in what is seen
      s.life = .32f + .3f * h3(i); s.from = s.on || no > 200 ? t : t - s.life * h1(i); s.on = false; for (int k = 0; k < 3 && !s.on; k++) { no++; s.p = {e.x + (part(life_mix(no, 8)) - .5f) * 960 / e.k, e.y + (part(life_mix(no, 9)) - .5f) * 540 / e.k}; s.on = open(s.p); } }
    if (s.on) D.splash(e.at(s.p.x, s.p.y), e.k, (float)((t - s.from) / s.life), a); } }
static void rain(const Eye& e, int at, double t, float a, float wind, int n) { // over everything
  static Dots D; D.begin(e); streaks(D, e, t, a, wind, n); if (at == 1) drops(D, e, t, a, n / 3 + 4, [](V2 p) { return walk_open({p.x / 67.5f, -p.y / 67.5f}); });
  if (at == 3) { const float all = share(e, 1.2f); for (int i = 0; i < 22; i++) { const float s = a * thin(all, h1(i + 300)); if (s <= 0) continue; const double k = t * (1.7f + h3(i)) + h1(i); const uint32_t turn = (uint32_t)k; const float x = 22 + part(life_mix((uint32_t)i, turn, 8)) * 1400, y = .5f * x + 109 + 14 * part(life_mix((uint32_t)i, turn, 9)); if (balcony_bare(x)) D.splash(e.at(x - 480 - 1.16f * 270 / 3.24f, y - 270 + .30f * 270 / 3.24f), e.k, (float)fmod(k, 1), s); } } // on the railing; x, y: in the view the balcony starts with
  D.show(); }
'''
mist='''static void mist(const Eye& from, double t, float a, bool night, bool house = false) { // long banks that drift along: like everything on the ground there one pixel down for two to the side. Nobody knows how large a cloud is, so they shrink less than the place. house: one stands there that hides those behind it
  static const char* const N[] = {"bank0", "bank1", "bank2"}; Eye e = from; const float k = std::max(.5f, std::min(1.5f, e.k)); e.x *= e.k / k; e.y *= e.k / k; e.k = k; const float w = 480 / k, h = 272 / k;
  struct Cut { float x0, x1, top, ts, low, ls; }; static std::vector<Cut> cut; cut.clear(); float foot = 0; if (house) { const float u = land_scale(); const auto& all = land_house(foot); auto at = [&](float x, float y) { return from.at(x * u, -y * u); }; foot = at(0, foot).y - at(0, foot).x / 2; for (const LandStrip& s : all) { const V2 a0 = at(s.x0, s.top0), a1 = at(s.x1, s.top1), b0 = at(s.x0, s.low0), b1 = at(s.x1, s.low1); cut.push_back({a0.x, a1.x, a0.y, (a1.y - a0.y) / (a1.x - a0.x), b0.y, (b1.y - b0.y) / (b1.x - b0.x)}); } }
  for (int i : {0, 3, 1, 4, 2, 5}) { Sprite* s = port_sprite(N[i % 3]); if (!s || !s->tex) continue; const V2 z{(float)s->tex->w, (float)s->tex->h}; const float W = 960 + z.x, X = (float)fmod(h3(i + 50) * W + t * (9 + 11 * h1(i + 70)), W), C = -470 + 165.f * i; const Ink c = fade(night ? ink(0xB0B8CE) : ~0u, a * (night ? .3f : .42f));
    for (float x = X + W * ceilf((e.x - w - z.x - X) / W); x < e.x + w; x += W) for (float y = C + 990 * ceilf((e.y - h - z.y - x / 2 - C) / 990); y + x / 2 < e.y + h; y += 990) { const V2 q = e.at(x, y + x / 2); const Area b{roundf(q.x), roundf(q.y), z.x * k, z.y * k}; if (cut.empty() || b.y + 80 * k - (b.x + 45 * k) / 2 > foot) { ui_sprite(s, b, c); continue; } // its lower edge begins 80 pixels below the corner of the drawing
      auto piece = [&](float x0, float x1, float top, float ts, float low, float ls) { x0 = std::max(x0, b.x); const float r = std::min(x1, b.r()); if (r > x0) ui_sprite_in(s, b, {x0, top, r - x0, low - top}, c, ts, ls); }; const float up = b.y - 4, down = b.b() + 4; piece(b.x, cut.front().x0, up, 0, down, 0); piece(cut.back().x1, b.r(), up, 0, down, 0);
      for (const Cut& p : cut) { const float d = std::max(0.f, b.x - p.x0); piece(p.x0, p.x1, up, 0, p.top + p.ts * d, p.ts); piece(p.x0, p.x1, p.low + p.ls * d, p.ls, down, 0); } } } }
static void haze(const Eye& e, Ink c) { // what is further away than the house gets paler
  static std::vector<V2> p; static std::vector<Ink> k; static std::vector<uint16_t> x; p.clear(); k.clear(); x.clear(); auto quad = [&](V2 a, V2 b, V2 r, V2 d) { const uint16_t o = (uint16_t)p.size(); for (V2 q : {a, b, r, d}) { p.push_back(q); k.push_back(c); } for (int i : {0, 1, 2, 2, 3, 0}) x.push_back((uint16_t)(o + i)); };
  float foot; const auto& all = land_house(foot); const float u = land_scale(), T = -2, B = 542; if (all.empty()) { ui_rect({0, T, 960, 544}, c); return; } auto at = [&](float X, float Y) { return e.at(X * u, -Y * u); }; const float l = at(all.front().x0, 0).x, r = at(all.back().x1, 0).x; if (l > 0) quad({0, T}, {l, T}, {l, B}, {0, B}); if (r < 960) quad({r, T}, {960, T}, {960, B}, {r, B});
  for (const LandStrip& s : all) { const V2 a = at(s.x0, s.top0), b = at(s.x1, s.top1), d = at(s.x0, s.low0), f = at(s.x1, s.low1); if (b.x <= 0 || a.x >= 960) continue; if (a.y > T || b.y > T) quad({a.x, std::min(a.y, T)}, {b.x, std::min(b.y, T)}, b, a); if (d.y < B || f.y < B) quad(d, f, {f.x, std::max(f.y, B)}, {d.x, std::max(d.y, B)}); }
  ui_mesh(p.data(), k.data(), (int)p.size(), x.data(), (int)x.size()); }
'''
s=s[:i]+rain+mist+s[l:]
a='else (at == 3 ? mist_garden : mist)(e, ui_calm ? 0 : t, a, light < 1); break;'
assert s.count(a)==1; s=s.replace(a,'else if (at == 1) mist(e, ui_calm ? 0 : t, a, light < 1); break; // on the balcony it lies behind it, see sky_land')
a='void sky_sound() {'
assert s.count(a)==1; s=s.replace(a,'''void sky_land(float a) { // between the rooms and what lies around them: what happens on the ground, and at home all of it, because it stays outside
  if (a < .02f || in_menu() || story_on() || !game_now()) return; const bool home = in_home(); const int k = sky_now(), at = home ? 2 : place(); if (!at) return; const double t = fmod(ui_in.now, 3600); const bool night = life_time() >= 2; const Eye e = eye(at); static Dots D; auto open = [](V2 p) { const float u = land_scale(); return land_bare({p.x / u, -p.y / u}); }; switch (k) {
    case SKY_BREEZE: if (home && !ui_calm) petals(e, t, a * (night ? .75f : 1)); break;
    case SKY_FOG: haze(e, ink(night ? 0x8E9AC0 : 0xDCE4F0, (night ? .20f : .30f) * a)); mist(e, ui_calm ? 0 : t, a, night, true); break;
    case SKY_RAIN: case SKY_STORM: { const bool storm = k == SKY_STORM; if (home) ui_rect({0, -2, 960, 544}, storm ? ink(0x101A36, .30f * a) : ink(0x1B2A4A, .16f * a)); if (ui_calm) break; D.begin(e); drops(D, e, t, a, storm ? 46 : 32, open); if (home) streaks(D, e, t, a, storm ? -.34f : -.12f, storm ? 128 : 84); D.show(); break; } default: break; } }
void sky_sound() {''')
open('/home/user/ntraholic-vita-port/port/'+W,'w').write(s)
sub(H,"void app_land(float alpha);","float land_scale(); /* pixels of the view a place starts with for one unit of its scene: one pixel of the sprites is 5/6 of such a pixel on the balcony, and the same here everywhere */ void app_land(float alpha);")
sub(C,"bool land_on() { return land != nullptr; }","bool land_on() { return land != nullptr; } float land_scale() { return land ? .8333333f / land->unit : 1; }")
