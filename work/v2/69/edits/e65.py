import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
R='/home/user/ntraholic-vita-port/port/'
# ---- the drawings: veils instead of cloud banks
p=R+'art/props.py'; s=open(p).read(); i=s.index("# ---- fog. Over the street and the balcony"); j=s.index("JOBS = {"); assert i<j
new='''# ---- fog: long thin veils without any outline, three steps of one weak white, so that they take on the colours of what lies below. They are kept lying level; over the ground the program lets them lean like
# everything there, one pixel down for two to the side
class Veil:
    def __init__(self, seed, long, high): self.seed, self.long, self.high = seed, long, high

    def drawn(self, scale):
        z = random.Random(self.seed); w, h = round(self.long * scale), round(self.high * scale); x = (np.arange(w) + .5) / w; y = (np.arange(h) + .5)[:, None]; a = np.zeros((h, w), np.float32)
        def wave(n, low): return sum(np.sin(6.2832 * (f * x + z.random())) * q for f, q in ((low * z.uniform(.8, 1.2) * 1.9 ** i, .52 * .62 ** i) for i in range(n)))
        mid = h * (.5 + .07 * wave(2, 1.1))
        def lens(a0, a1, at, thick, power=.8):  # from a0 to a1 of the length, pointed at both ends, each edge with waves of its own
            u = np.clip((x - a0) / (a1 - a0), 0, 1); e = (4 * u * (1 - u)) ** power * thick * h; c = mid + at * h; up, low = c - e * (1 + .34 * wave(4, 2.3)), c + e * (.72 + .26 * wave(3, 1.9)); return np.clip(y - up + .5, 0, 1) * np.clip(low - y + .5, 0, 1) * (e > .3)
        one = np.maximum(lens(0, 1, 0, .34), np.maximum(lens(.04, .46, -.27, .07), lens(.5, .97, .29, .08))); two = lens(.09, .9, .01, .22); three = lens(.24, .76, .0, .115); a = .36 * one + .34 * two * one + .30 * three * two * one
        return np.dstack([np.full((h, w, 3), 255, np.uint8), np.round(a * 255).astype(np.uint8)])


'''
s=s[:i]+new+s[j:]
a='''**{f"bank{k}": (lambda k=k: bank(k)) for k in range(3)}, **{f"row{k}": (lambda k=k: row(k)) for k in range(3)}, "wall": wall, '''
assert s.count(a)==1; s=s.replace(a,'''"veil0": lambda: Veil(71, 1040, 104), "veil1": lambda: Veil(72, 820, 84), "veil2": lambda: Veil(73, 1240, 124), '''); open(p,'w').write(s)
import subprocess; print(subprocess.run(['grep','-n','MIST','-r',R+'art'],capture_output=True,text=True).stdout[:600])
# ---- the program
V='engine/vui.cpp'
sub(V,"void ui_sprite_in(Sprite* s, Area b, Area cut, Ink c, float slope, float under) { // the same, but only what lies inside cut; worked out here, so that it also fits when the group is turned","void ui_sprite_in(Sprite* s, Area b, Area cut, Ink c, float slope, float under, float lean) { // the same, but only what lies inside cut; worked out here, so that it also fits when the group is turned")
sub(V,"away(cut.x, cut.y, cut.r(), cut.b())) || away(b.x, b.y, b.r(), b.b())) return; const float k = std::min(b.w / w, b.h / h), ox","away(cut.x, cut.y, cut.r(), cut.b())) || away(b.x, b.y, b.r(), b.b() + std::max(0.f, lean * b.w))) return; const float k = std::min(b.w / w, b.h / h), ox")
sub(V,"a[i] = {ox + (s->pos[j].x - s->bmin.x) * k, oy - (s->pos[j].y - s->bmin.y) * k, s->uv[j].x, s->uv[j].y}; }","const float X_ = (s->pos[j].x - s->bmin.x) * k; a[i] = {ox + X_, oy - (s->pos[j].y - s->bmin.y) * k + lean * X_, s->uv[j].x, s->uv[j].y}; }")
sub('engine/vui.h',"void ui_sprite_in(Sprite* s, Area b, Area cut, Ink c, float slope = 0, float under = 9); /* slope: how much the upper and lower side of cut go down for one to the right; under: the lower side, if it goes another way */","void ui_sprite_in(Sprite* s, Area b, Area cut, Ink c, float slope = 0, float under = 9, float lean = 0); /* slope: how much the upper and lower side of cut go down for one to the right; under: the lower side, if it goes another way; lean: how much the sprite itself does */")
p=R+'engine/weather.cpp'; s=open(p).read(); i=s.index("static void mist(const Eye& from"); j=s.index("static void petals(")
new='''// fog is hardly more than a veil: its colour comes from the place and the time of day, nothing in it has an edge that stands out
static Ink fog_ink(int at) { static const Ink C[] = {ink(0xE6ECF2), ink(0xF1E7D6), ink(0xB3A6CC), ink(0x7C88B4)}; return at == 1 ? ink(0x8F88A8) : C[at == 5 ? std::min(1, life_time()) : life_time()]; }
static void mist(const Eye& from, double t, Ink c, float a, bool house = false) { // long veils that drift along: like everything on the ground there one pixel down for two to the side. Nobody knows how large one is, so they shrink less than the place. house: one stands there that hides those behind it
  static const char* const N[] = {"veil0", "veil1", "veil2"}; Eye e = from; const float k = std::max(.45f, std::min(1.4f, e.k)); e.x *= e.k / k; e.y *= e.k / k; e.k = k; const float w = 480 / k, h = 272 / k;
  struct Cut { float x0, x1, top, ts, low, ls; }; static std::vector<Cut> cut; cut.clear(); float foot = 0; if (house) { const float u = land_scale(); const auto& all = land_house(foot); auto at = [&](float x, float y) { return from.at(x * u, -y * u); }; foot = at(0, foot).y - at(0, foot).x / 2; for (const LandStrip& s : all) { const V2 a0 = at(s.x0, s.top0), a1 = at(s.x1, s.top1), b0 = at(s.x0, s.low0), b1 = at(s.x1, s.low1); cut.push_back({a0.x, a1.x, a0.y, (a1.y - a0.y) / (a1.x - a0.x), b0.y, (b1.y - b0.y) / (b1.x - b0.x)}); } }
  for (int i : {0, 3, 1, 4, 2, 5}) { Sprite* s = port_sprite(N[i % 3]); if (!s || !s->tex) continue; const V2 z{(float)s->tex->w, (float)s->tex->h}; const float W = 700 + z.x, H = 1110, X = (float)fmod(h3(i + 50) * W + t * (7 + 9 * h1(i + 70)), W), C = -470 + 185.f * i, own = a * (.85f + .15f * sinf((float)fmod(t * (.21 + .05 * i) + i, 6.2831853)));
    for (float x = X + W * ceilf((e.x - w - z.x - X) / W); x < e.x + w; x += W) for (float y = C + H * ceilf((e.y - h - z.y - z.x / 2 - x / 2 - C) / H); y + x / 2 < e.y + h; y += H) { const V2 q = e.at(x, y + x / 2); const Area b{q.x, q.y, z.x * k, z.y * k}; const float down = b.b() + b.w / 2 + 4; if (down < -2 || b.x > 960) continue; const Ink ci = fade(c, own);
      auto piece = [&](float x0, float x1, float top, float ts, float low, float ls) { const float l = std::max({x0, b.x, 0.f}), r = std::min({x1, b.r(), 960.f}); if (r > l) ui_sprite_in(s, b, {l, top + ts * (l - x0), r - l, low + ls * (l - x0) - top - ts * (l - x0)}, ci, ts, ls, .5f); }; if (cut.empty() || b.y + b.h * .9f - b.x / 2 > foot) { piece(b.x, b.r(), b.y - 1, .5f, b.b() + 1, .5f); continue; }
      piece(b.x, cut.front().x0, b.y - 4, 0, down, 0); piece(cut.back().x1, b.r(), b.y - 4, 0, down, 0); for (const Cut& p : cut) { piece(p.x0, p.x1, b.y - 4, 0, p.top, p.ts); piece(p.x0, p.x1, p.low, p.ls, down, 0); } } } }
static void haze(const Eye& e, Ink c, float far, float near) { // what is further away gets paler, the house does not. far, near: how much at the upper and at the lower edge of the picture
  static std::vector<V2> p; static std::vector<Ink> k; static std::vector<uint16_t> x; p.clear(); k.clear(); x.clear(); const float T = -2, B = 542; auto quad = [&](V2 a, V2 b, V2 r, V2 d) { const uint16_t o = (uint16_t)p.size(); for (V2 q : {a, b, r, d}) { p.push_back(q); k.push_back(fade(c, clamp01(far + (near - far) * (q.y - T) / (B - T)))); } for (int i : {0, 1, 2, 2, 3, 0}) x.push_back((uint16_t)(o + i)); };
  float foot; const auto& all = land_house(foot); const float u = land_scale(); if (all.empty()) { ui_fade({0, T, 960, 544}, fade(c, far), fade(c, near)); return; } auto at = [&](float X, float Y) { return e.at(X * u, -Y * u); }; const float l = at(all.front().x0, 0).x, r = at(all.back().x1, 0).x; if (l > 0) quad({0, T}, {l, T}, {l, B}, {0, B}); if (r < 960) quad({r, T}, {960, T}, {960, B}, {r, B});
  for (const LandStrip& s : all) { V2 a = at(s.x0, s.top0), b = at(s.x1, s.top1), d = at(s.x0, s.low0), f = at(s.x1, s.low1); if (b.x <= 0 || a.x >= 960) continue; auto trim = [](V2& m, V2& n) { const float i = (n.y - m.y) / (n.x - m.x); if (m.x < 0) { m.y -= i * m.x; m.x = 0; } if (n.x > 960) { n.y -= i * (n.x - 960); n.x = 960; } }; trim(a, b); trim(d, f);
    auto part_ = [&](V2 m, V2 n, bool above) { m.y = std::max(T, std::min(B, m.y)); n.y = std::max(T, std::min(B, n.y)); if (above ? m.y > T || n.y > T : m.y < B || n.y < B) { if (above) quad({m.x, T}, {n.x, T}, n, m); else quad(m, n, {n.x, B}, {m.x, B}); } }; auto side = [&](V2 m, V2 n, bool above) { for (float y : {T, B}) if ((m.y - y) * (n.y - y) < 0) { const V2 c_{m.x + (n.x - m.x) * (y - m.y) / (n.y - m.y), y}; if ((m.y - (y == T ? B : T)) * (n.y - (y == T ? B : T)) < 0) { const float o = y == T ? B : T; const V2 d_{m.x + (n.x - m.x) * (o - m.y) / (n.y - m.y), o}; if (c_.x < d_.x) { part_(m, c_, above); part_(c_, d_, above); part_(d_, n, above); } else { part_(m, d_, above); part_(d_, c_, above); part_(c_, n, above); } return; } part_(m, c_, above); part_(c_, n, above); return; } part_(m, n, above); }; side(a, b, true); side(d, f, false); }
  if (!x.empty()) ui_mesh(p.data(), k.data(), (int)p.size(), x.data(), (int)x.size()); }
static void fog_ride(float t, float a) { // who rides sees less of what is coming: it gets thicker towards the right, and veils pass by
  const Ink c = fog_ink(5); ui_side({330, -2, 390, 544}, fade(c, 0), fade(c, .46f * a)); ui_side({720, -2, 240, 544}, fade(c, .46f * a), fade(c, .72f * a)); static const float at[] = {392, 96, 214, 470}, v[] = {58, 26, 40, 118}; for (int i = 0; i < 4; i++) { static const char* const N[] = {"veil0", "veil1", "veil2", "veil0"}; const V2 z = sk_size(N[i]); const float W = 960 + z.x; Sprite* s = port_sprite(N[i]); ui_sprite(s, {960 - (float)fmod(h3(i + 60) * W + t * v[i], W), at[i] + 5 * sinf((float)fmod(t * (.3f + .1f * i) + i, 6.2831853)), z.x, z.y}, fade(c, a * .5f)); } }
'''
s=s[:i]+new+s[j:]
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
r('case SKY_FOG: ui_rect({0, -2, 960, 544}, ink(0xC9D3E4, .10f * a)); if (at == 5) fog_ride(ui_calm ? 0 : (float)t, a); /* who rides sees less of what is coming */ else if (at == 1) mist(e, ui_calm ? 0 : t, a, light < 1); break; // on the balcony it lies behind it, see sky_land',
  'case SKY_FOG: { const Ink c = fog_ink(at); if (at == 5) { fog_ride(ui_calm ? 0 : (float)t, a); break; } ui_fade({0, -2, 960, 544}, fade(c, (at == 1 ? .30f : .09f) * a), fade(c, (at == 1 ? .10f : .05f) * a)); if (at == 1) mist(e, ui_calm ? 0 : t, c, a * .42f); break; } // on the balcony it lies behind it, see sky_land')
r('case SKY_FOG: haze(e, ink(night ? 0x8E9AC0 : 0xDCE4F0, (night ? .20f : .30f) * a)); mist(e, ui_calm ? 0 : t, a, night, true); break;','case SKY_FOG: { const Ink c = fog_ink(at); haze(e, c, .46f * a, .20f * a); mist(e, ui_calm ? 0 : t, c, a * .5f, true); break; }')
r('else if (k == SKY_FOG) for (int i = 0; i < 3; i++) { const V2 z = sk_size("row2"); const float W = b.w + z.x; sk_lay("row2", b.x + roundf((float)fmod(h2(i) * W + (ui_calm ? 0 : t * (6 + 5 * i)), W) - z.x), b.b() - 88 + 22 * i, .55f); }',
  'else if (k == SKY_FOG) { const Ink c = blend(low, ink(0xFFFFFF), time == 3 ? .12f : .35f); ui_fade({b.x, b.b() - 96, b.w, 96}, fade(c, .15f), fade(c, .7f)); for (int i = 0; i < 3; i++) { Sprite* s = port_sprite(i & 1 ? "veil1" : "veil0"); const V2 z = sk_size(i & 1 ? "veil1" : "veil0"); const float w = z.x * .42f, W = b.w + w; ui_sprite(s, {b.x + (float)fmod(h2(i) * W + (ui_calm ? 0 : t * (5 + 4 * i)), W) - w, b.b() - 82 + 24 * i, w, z.y * .42f}, fade(c, .6f)); } }')
open(p,'w').write(s)
