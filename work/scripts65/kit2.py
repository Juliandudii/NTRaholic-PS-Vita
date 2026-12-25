import sys
p='/home/user/ntraholic-vita-port/port/engine/vui.cpp'; s=open(p,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    k=s.count(a)
    if k!=n: sys.exit('%d times: %s' % (k,a[:140]))
    s=s.replace(a,b)

# ---- lists know more about themselves
sub('struct List { uint32_t id; Area view; float at = 0, v = 0, content = 0, to = -1; int seen = 0; bool grabbed = false; }; }',
    'struct List { uint32_t id; Area view; float at = 0, v = 0, content = 0, to = -1, raw = 0; int seen = 0; bool grabbed = false, caught = false; }; struct Clip { Area b, in; }; /* where it cuts, and what a finger can reach */ struct Grp { float a, b, c, d, x, y, k; bool on; size_t from; }; }')

# ---- groups
sub('static std::vector<Area> clips; static std::vector<Area>* clipAt = &clips;\nstatic float softTop, softLow; static void flush() { if (softTop + softLow > 0 && !clipAt->empty()) { Area c = clipAt->back(); for',
    '''static std::vector<Clip> clips; static std::vector<Grp> grps;
static void settle(const Grp& g) { if (g.on) for (size_t i = g.from; i < V.size(); i++) { UiV& p = V[i]; const float x = p.x, y = p.y; p.x = g.a * x + g.c * y + g.x; p.y = g.b * x + g.d * y + g.y; if (g.k < 1) p.c = fade(p.c, g.k); } }
static Area moved(Area b) { for (size_t i = grps.size(); i-- > 0;) { const Grp& g = grps[i]; if (!g.on) continue; float x0 = 1e9f, y0 = 1e9f, x1 = -1e9f, y1 = -1e9f; for (int k = 0; k < 4; k++) { const float x = k & 1 ? b.r() : b.x, y = k & 2 ? b.b() : b.y, X = g.a * x + g.c * y + g.x, Y = g.b * x + g.d * y + g.y; x0 = std::min(x0, X); x1 = std::max(x1, X); y0 = std::min(y0, Y); y1 = std::max(y1, Y); } b = {x0, y0, x1 - x0, y1 - y0}; } return b; }
static float softTop, softLow; static void flush() { for (size_t i = grps.size(); i-- > 0;) { settle(grps[i]); grps[i].from = 0; } if (softTop + softLow > 0 && !clips.empty()) { Area c = clips.back().b; for''')
sub('ui_tris(now_, clipAt->empty() ? nullptr : &clipAt->back(), V.data()','ui_tris(now_, clips.empty() ? nullptr : &clips.back().b, V.data()')
sub('static bool away(float x0, float y0, float x1, float y1) { Area c = clipAt->empty() ? Area{0, 0, 960, 540} : clipAt->back(); return',
    '''void ui_push(V2 p, float scale, V2 shift, float alpha, float turn) { const float cs = turn ? cosf(turn * 6.2831853f) * scale : scale, sn = turn ? sinf(turn * 6.2831853f) * scale : 0; grps.push_back({cs, sn, -sn, cs, p.x + shift.x - (cs * p.x - sn * p.y), p.y + shift.y - (sn * p.x + cs * p.y), clamp01(alpha), scale != 1 || turn || shift.x || shift.y || alpha < 1, V.size()}); }
void ui_pop() { if (grps.empty()) return; settle(grps.back()); grps.pop_back(); }
static bool away(float x0, float y0, float x1, float y1) { Area c = clips.empty() ? Area{0, 0, 960, 540} : clips.back().b; if (!grps.empty()) { Area m = moved({x0, y0, x1 - x0, y1 - y0}); x0 = m.x; y0 = m.y; x1 = m.r(); y1 = m.b(); } return''')
sub('void ui_clip(Area b) { flush(); if (!clips.empty()) { Area o = clips.back(); float x = std::max(b.x, o.x), y = std::max(b.y, o.y); b = {x, y, std::max(0.f, std::min(b.r(), o.r()) - x), std::max(0.f, std::min(b.b(), o.b()) - y)}; } clips.push_back(b); } void ui_unclip()',
    'static Area both(Area a, Area b) { const float x = std::max(a.x, b.x), y = std::max(a.y, b.y); return {x, y, std::max(0.f, std::min(a.r(), b.r()) - x), std::max(0.f, std::min(a.b(), b.b()) - y)}; } void ui_clip(Area b) { flush(); Clip c{moved(b), b}; if (!clips.empty()) c = {both(c.b, clips.back().b), both(b, clips.back().in)}; clips.push_back(c); } void ui_unclip()')

# ---- input: everything up to the drawing of a picture's start
a=s.index('// ---- input\nUiIn ui_in;'); b=s.index('void ui_flush() { flush(); }')
new=r'''// ---- input
UiIn ui_in; static std::vector<Reg> regs, regsWas; static uint32_t blocked; static double stepAt; static uint32_t stepOn; bool ui_dead, ui_finger, ui_page, ui_edge; uint32_t ui_grab;
static uint32_t focus_, pressed_, aim_, long_; static bool pressWide; static int wantedFor; static bool movedFocus; static Area mark; static bool markOn, markSeen; static float markT, markKick; static bool holds(const Reg& r, V2 p);
static std::unordered_map<uint32_t, List> lists; static List* inList; static std::unordered_map<uint32_t, float> eases; static int turn_;
bool ui_takes(V2 p) { for (Reg& r : regsWas) if (r.b.has(p)) return true; return false; }
// The newest finger leads: who taps with both thumbs in turn has the second one down before the first one is up. A finger that was down when a page opened, or that belongs to the game, never leads.
static int lead, leadNext, known[2]; // fingers by their numbers, 0: none
void ui_no_touch() { lead = leadNext = 0; ui_in.touch = ui_in.down = ui_in.up = ui_in.drag = false; ui_in.axis = 0; } void ui_quiet() { blocked = ~0u; ui_in.hit = ui_in.step = 0; ui_no_touch(); } void ui_cancel() { pressed_ = 0; }
static bool finger(const PadState& s, V2& at) {
  int fresh = 0; for (int i = 0; i < s.touches; i++) if (s.tid[i] != known[0] && s.tid[i] != known[1]) fresh = s.tid[i]; for (int i = 0; i < 2; i++) known[i] = i < s.touches ? s.tid[i] : 0;
  if (fresh && (!lead || ui_page)) { if (lead && ui_in.touch) { leadNext = fresh; lead = 0; return false; /* the one before is let go first */ } lead = fresh; leadNext = 0; } else if (leadNext) { lead = leadNext; leadNext = 0; }
  if (lead) for (int i = 0; i < s.touches; i++) if (s.tid[i] == lead) { at = {s.tx[i] * .5f, 540 - s.ty[i] * .5f}; return true; } lead = 0; return false; }
namespace { struct Dot { double t; V2 p; }; struct Push { uint32_t id = 0; float x = 0, v = 0; bool down = false; }; struct Ring { V2 at; double born = -9, gone = -9; bool hit = false; }; } static Dot trail[8]; static int trailN; static Push pushes[6]; static Ring rings[4]; static int ringN; static bool ringOn;
static V2 speed() { // of the finger over the last tenth of a second: a straight line laid through its places
  const int n = std::min(trailN, 8); if (n < 2) return {0, 0}; const Dot& z = trail[(trailN - 1) & 7]; float k = 0, st = 0, sx = 0, sy = 0, stt = 0, stx = 0, sty = 0; for (int i = 0; i < n; i++) { const Dot& d = trail[(trailN - 1 - i) & 7]; const float t = (float)(d.t - z.t), x = d.p.x - z.p.x, y = d.p.y - z.p.y; if (t < -.09f) break; k++; st += t; sx += x; sy += y; stt += t * t; stx += t * x; sty += t * y; } const float q = k * stt - st * st; return k < 2 || q < 1e-8f ? V2{0, 0} : V2{(k * stx - st * sx) / q, (k * sty - st * sy) / q}; }
static Push* push_of(uint32_t id, bool make) { Push* f = nullptr; for (Push& p : pushes) { if (p.id == id) return &p; if (!p.id) f = &p; } if (!make || ui_calm) return nullptr; if (!f) f = &pushes[id % 6]; *f = Push(); f->id = id; return f; }
static void ring_new(V2 p) { rings[ringN & 3] = {p, ui_in.now, -9, false}; ringN++; ringOn = true; } static void ring_end(bool hit) { if (!ringOn) return; ringOn = false; Ring& r = rings[(ringN - 1) & 3]; r.gone = ui_in.now; r.hit = hit; }
static float edgePull; static bool edgeOn; static void edge(float dt) { // a finger that comes in from the left edge goes back, like the round button
  if (ui_in.down) edgeOn = ui_edge && ui_in.at.x < 18; if (edgeOn) { const float dx = ui_in.at.x - ui_in.start.x, dy = fabsf(ui_in.at.y - ui_in.start.y); if (dy > 36 && dy > dx) edgeOn = false; else if (ui_in.touch) { edgePull = clamp01(dx / 80); if (dx > 12) pressed_ = 0; } else { if (ui_in.up && (edgePull >= 1 || (edgePull > .4f && ui_in.vel.x > 450))) ui_in.hit |= PB_BACK; edgeOn = false; } }
  if (!edgeOn && (edgePull -= edgePull * (1 - expf(-16 * dt))) < .01f) edgePull = 0; }
void ui_input(const PadState& s, float dt) {
  ui_in.dt = dt; ui_in.now += dt; uint32_t b = s.buttons; if (hypotf(s.lx, s.ly) > .55f) b |= fabsf(s.lx) > fabsf(s.ly) ? (s.lx > 0 ? PB_RIGHT : PB_LEFT) : (s.ly > 0 ? PB_UP : PB_DOWN); uint32_t raw = b; blocked &= raw; b &= ~blocked; ui_in.hit = b & ~ui_in.held; ui_in.held = b; ui_in.rx = s.rx; ui_in.ry = s.ry;
  const uint32_t D = PB_UP | PB_DOWN | PB_LEFT | PB_RIGHT; ui_in.step = ui_in.hit & D; if (ui_in.step) { stepOn = ui_in.step; stepAt = ui_in.now + .34; } else if (stepOn && (b & stepOn) == stepOn) { if (ui_in.now >= stepAt) { ui_in.step = stepOn; stepAt = ui_in.now + .085; } } else stepOn = 0; if (ui_in.hit) ui_in.pad = true;
  V2 at = ui_in.at; const bool t = finger(s, at); ui_in.down = t && !ui_in.touch; ui_in.up = !t && ui_in.touch; if (ui_in.down) { ui_in.start = at; ui_in.drag = ui_in.pad = false; ui_in.axis = 0; ui_in.far = 0; ui_in.move = {0, 0}; ui_in.downAt = ui_in.now; trailN = 0; aim_ = 0; for (Reg& r : regsWas) if (holds(r, at)) aim_ = r.id; } else ui_in.move = {at.x - ui_in.at.x, at.y - ui_in.at.y}; ui_in.at = at; ui_in.touch = t;
  if (t) { trail[trailN++ & 7] = {ui_in.now, at}; const float dx = at.x - ui_in.start.x, dy = at.y - ui_in.start.y, d = hypotf(dx, dy); ui_in.far = std::max(ui_in.far, d); if (d > 9 && !ui_in.drag) { ui_in.drag = true; ui_in.axis = fabsf(dx) > fabsf(dy) ? 1 : 2; } } ui_in.vel = t || ui_in.up ? speed() : V2{0, 0}; edge(dt); markKick -= markKick * (1 - expf(-14 * dt));
  for (Push& p : pushes) if (p.id) { for (float left = std::min(dt, .1f); left > 0; left -= 1 / 240.f) { const float h = std::min(left, 1 / 240.f); p.v += ((p.down ? 1 : 0) - p.x) * 1500 * h - p.v * 46 * h; p.x += p.v * h; } if (ui_calm || (!p.down && fabsf(p.x) < .004f && fabsf(p.v) < .1f)) p.id = 0; p.down = false; } } // a thing that is held says so again in every picture
void ui_focus(uint32_t id, bool now) { focus_ = id; wantedFor = id ? 3 : 1; /* it may take a picture until the thing is there */ if (now) markOn = false; } uint32_t ui_focused() { return focus_; } bool ui_moved() { return movedFocus; }
bool ui_calm; float ui_ease(uint32_t id, float to, float speed) { auto i = eases.find(id); if (i == eases.end() || (ui_calm && speed > .01f)) return eases[id] = to; float& v = i->second; v += (to - v) * (1 - expf(-speed * ui_in.dt)); if (fabsf(v - to) < .002f) v = to; return v; } float ui_ease_set(uint32_t id, float v) { return eases[id] = v; }
namespace { struct Swing { float x, v; }; struct Pager { float x = 0, v = 0, x0 = 0, from = 0; int seen = -9; bool mine = false; }; } static std::unordered_map<uint32_t, Swing> swings; static std::unordered_map<uint32_t, Pager> pagers;
static bool swing(float& x, float& v, float to, float stiff, float damp) { if (ui_calm) { x = to; v = 0; return true; } for (float left = std::min(ui_in.dt, .1f); left > 0; left -= 1 / 240.f) { const float h = std::min(left, 1 / 240.f); v += ((to - x) * stiff - v * damp) * h; x += v * h; } return false; }
float ui_spring(uint32_t id, float to, float stiff, float damp) { auto i = swings.find(id); if (i == swings.end()) { swings[id] = {to, 0}; return to; } Swing& s = i->second; if (s.x == to && !s.v) return to; swing(s.x, s.v, to, stiff, damp); if (fabsf(s.x - to) < .0015f && fabsf(s.v) < .02f) { s.x = to; s.v = 0; } return s.x; } void ui_spring_set(uint32_t id, float x, float v) { swings[id] = {x, v}; }
int ui_pager(uint32_t id, Area a, int at, int n, float width, float& shift) {
  Pager& p = pagers[id]; if (p.seen != turn_ - 1 && p.seen != turn_) { p = Pager(); p.x = (float)at; } p.seen = turn_; if (!p.mine && !ui_dead && ui_in.touch && ui_in.axis == 1 && n > 1 && !ui_grab && a.has(ui_in.start)) { p.mine = true; p.x0 = p.x; p.from = ui_in.at.x; ui_grab = id; }
  if (p.mine) { pressed_ = 0; if (ui_in.touch) { const float x = p.x0 - (ui_in.at.x - p.from) / width, lo = 0, hi = (float)(n - 1); p.x = x < lo ? (x - lo) * .3f : x > hi ? hi + (x - hi) * .3f : x; } else { p.mine = false; p.v = -ui_in.vel.x / width; const float aim = p.x + p.v * .16f; at = std::max(std::max(0, at - 1), std::min(std::min(n - 1, at + 1), (int)lroundf(aim))); ui_grab = 0; } }
  else { swing(p.x, p.v, (float)at, 230, 27); if (fabsf(p.x - at) < .0012f && fabsf(p.v) < .02f) { p.x = (float)at; p.v = 0; } } shift = p.x; return at; }
static bool holds(const Reg& r, V2 p) { if (!r.b.has(p)) return false; if (!r.list) return true; auto l = lists.find((uint32_t)r.list); return l == lists.end() || l->second.view.has(p); }
static void take(uint32_t id, const Area& b, bool finger) { pressed_ = id; pressWide = b.w > 400 && b.h > 300; if (!finger) focus_ = id; if (!pressWide) ring_new(ui_in.at); }
Item ui_item(uint32_t id, Area b, bool usable, bool bracket) {
  Item r; usable &= !ui_dead; const Area vis = clips.empty() ? b : both(b, clips.back().in); if (usable) { regs.push_back({id, ui_finger ? vis : b, inList ? (int)inList->id : 0, ui_finger}); r.on = !ui_finger && ui_in.pad && focus_ == id; if (ui_in.down && vis.has(ui_in.at) && (!aim_ || aim_ == id) && !(inList && inList->caught)) take(id, vis, ui_finger);
    if (pressed_ == id) { const float m = inList ? 8.f : 26.f; const bool in = Area{vis.x - m, vis.y - m, vis.w + 2 * m, vis.h + 2 * m}.has(ui_in.at) && (!pressWide || ui_in.far < 30); r.held = ui_in.touch && in; if (ui_in.up && in) { r.hit = true; ring_end(true); } if (r.held) if (Push* p = push_of(id, true)) p->down = true; } // a finger may slip a little without letting go of the thing
    if (r.on && (ui_in.hit & PB_OK)) { r.hit = true; markKick = 1; if (Push* p = push_of(id, true)) p->v += 24; } if (const Push* p = push_of(id, false)) r.push = p->x; }
  r.glow = ui_ease(id ^ 0x5a5a5a5a, r.on || r.held ? 1.f : 0.f, r.held ? 70 : r.on ? 22 : 12); if (r.on && bracket && !markSeen) { markSeen = true; if (!markOn) { mark = b; markOn = true; markT = 0; } else { float k = 1 - expf(-26 * ui_in.dt); mark = {mark.x + (b.x - mark.x) * k, mark.y + (b.y - mark.y) * k, mark.w + (b.w - mark.w) * k, mark.h + (b.h - mark.h) * k}; } }
  return r; }
void ui_dip(const Item& i, Area b) { ui_push(b.mid(), 1 - i.push * std::min(.075f, 10 / std::max(b.w, b.h))); }
bool ui_long(uint32_t id) { if (ui_dead || pressed_ != id || !ui_in.touch || ui_in.far > 14) return false; long_ = id; if (ui_in.now - ui_in.downAt < .48) return false; pressed_ = 0; ring_end(true); ui_sound(US_TICK); return true; }
static float give(float over, float h) { return h * (1 - 1 / (over * .55f / h + 1)); } // a list that is pulled beyond its end follows less and less
float ui_scroll(uint32_t id, Area view, float content, Ink bar, float off) { // bar: the colour of the thin line beside it that shows where the list is; off: how far to its right
  List& l = lists[id]; l.id = id; l.view = view; l.content = content; if (l.seen != turn_ - 1 && l.seen != turn_) { l.at = l.v = 0; l.to = -1; l.grabbed = l.caught = false; } l.seen = turn_; const float most = std::max(0.f, content - view.h), dt = ui_in.dt; const bool slide = ui_grab; if (!ui_in.touch) ui_grab = 0;
  if (!ui_dead && ui_in.down && view.has(ui_in.at)) { l.grabbed = true; l.caught = fabsf(l.v) > 60; /* a list on the move is only stopped */ l.raw = l.at; l.v = 0; l.to = -1; } if (l.grabbed && !ui_in.touch) { l.grabbed = l.caught = false; if (ui_in.up && ui_in.axis == 2 && !slide) { l.v = std::max(-5200.f, std::min(5200.f, -ui_in.vel.y)); if (fabsf(l.v) < 70) l.v = 0; } }
  if (l.grabbed) { if (!slide && ui_in.axis == 2) { if (pressed_) { pressed_ = 0; ring_end(false); } l.raw -= ui_in.move.y; l.at = l.raw < 0 ? -give(-l.raw, view.h) : l.raw > most ? most + give(l.raw - most, view.h) : l.raw; } }
  else { if (!ui_dead && fabsf(ui_in.ry) > .1f) { l.v += (-ui_in.ry * 1100 - l.v) * (1 - expf(-14 * dt)); l.to = -1; } if (l.to >= 0) { l.at += (l.to - l.at) * (1 - expf(-18 * dt)); l.v = 0; if (fabsf(l.at - l.to) < .5f) { l.at = l.to; l.to = -1; } }
    else { const float lim = std::max(0.f, std::min(most, l.at)); if (l.at != lim) { if (ui_calm) l.v = 0; for (float left = std::min(dt, .1f); left > 0; left -= 1 / 240.f) { const float h = std::min(left, 1 / 240.f); l.v += ((lim - l.at) * 190 - l.v * 27.6f) * h; l.at += l.v * h; } if (fabsf(l.at - lim) < .4f && fabsf(l.v) < 14) { l.at = lim; l.v = 0; } } else { l.at += l.v * dt; l.v *= expf(-2.3f * dt); if (fabsf(l.v) < 8) l.v = 0; } } } // beyond the end a spring brings it back without swinging
  if (most > 0) { const bool go = l.v != 0 || l.to >= 0 || (l.grabbed && ui_in.axis == 2); const float a = ui_ease(id ^ 0x3c3c3c3c, go ? 1.f : .55f, go ? 30 : 3), w = 3 + 2 * a, k = clamp01(l.at / most), over = std::max(0.f, std::max(-l.at, l.at - most)), h = std::max(24.f, std::max(36.f, view.h * view.h / content) - over * .6f); ui_round({view.r() + off + 4 - w, view.y + (view.h - h) * k, w, h}, w / 2, fade(bar, a)); } inList = &l; ui_clip(view); return roundf(l.at); }
void ui_soft(float top, float low) { flush(); softTop = std::max(0.f, top); softLow = std::max(0.f, low); } void ui_scroll_end() { ui_soft(0, 0); ui_unclip(); inList = nullptr; } void ui_scroll_to(uint32_t id, float at) { List& l = lists[id]; l.to = std::max(0.f, std::min(at, std::max(0.f, l.content - l.view.h))); }
'''
old=s[a:b]; nav=old[old.index('static void navigate() {'):]
s=s[:a]+new+nav+s[b:]

# ---- around a picture
sub('void ui_open() { if (!sheet || sheetFull) sheet_clear(); V.clear(); X.clear(); now_ = sheet; clips.clear(); regs.clear(); markSeen = false; inList = nullptr; turn_++; }',
    'void ui_open() { if (!sheet || sheetFull) sheet_clear(); V.clear(); X.clear(); now_ = sheet; clips.clear(); grps.clear(); regs.clear(); markSeen = false; inList = nullptr; long_ = 0; turn_++; }')
a=s.index('void ui_close() { // the corners'); b=s.index('#ifndef __vita__\nint ui_reach(')
s=s[:a]+r'''static void aim() { // a finger that came down on nothing, or on a place as large as the screen, means the small thing beside it
  if (!ui_in.down || !ui_page || (pressed_ && !pressWide)) return; for (List* l = nullptr; Reg& r : regs) { (void)l; if (r.list) if (auto q = lists.find((uint32_t)r.list); q != lists.end() && q->second.caught) return; } const Reg* best = nullptr; float most = pressed_ ? 10 : 16; for (const Reg& r : regs) { if (r.id == pressed_ || (r.b.w > 400 && r.b.h > 300)) continue; Area b = r.b; if (r.list) if (auto l = lists.find((uint32_t)r.list); l != lists.end()) { b = both(b, l->second.view); if (b.w <= 0 || b.h <= 0) continue; } const float dx = std::max(0.f, std::max(b.x - ui_in.at.x, ui_in.at.x - b.r())), dy = std::max(0.f, std::max(b.y - ui_in.at.y, ui_in.at.y - b.b())), d = hypotf(dx, dy); if (d <= most) { most = d; best = &r; } }
  if (best) take(best->id, best->b, best->finger); }
static void touches() { // what a finger sees of itself: a soft disc that stays under it, and a ring when it lets go; from the left edge the sign for going back; around a finger that rests, how long it still takes
  if (ringOn) { Ring& r = rings[(ringN - 1) & 3]; r.at = ui_in.at; if (!ui_in.touch || !pressed_) ring_end(false); } if (!ui_calm) for (const Ring& r : rings) { const float in = out3((float)(ui_in.now - r.born) / .16f); if (r.gone < 0) { if (r.born > 0 && ringOn && &r == &rings[(ringN - 1) & 3]) ui_disc(r.at.x, r.at.y, 15 + 17 * in, fade(C_PAPER, .20f * in)); continue; } const float q = (float)(ui_in.now - r.gone) / (r.hit ? .34f : .16f); if (q >= 1) continue; if (r.hit) { const float o = out3(q), R = 32 + 24 * o; ui_disc(r.at.x, r.at.y, R - 2, fade(C_PAPER, .16f * (1 - o))); ui_ring({r.at.x - R, r.at.y - R, 2 * R, 2 * R}, R, 3.2f * (1 - q) + .6f, fade(C_PINK, .75f * (1 - q))); } else ui_disc(r.at.x, r.at.y, 32, fade(C_PAPER, .20f * (1 - q))); }
  if (long_ && long_ == pressed_) if (const float t = (float)(ui_in.now - ui_in.downAt - .16) / .32f; t > 0) { ui_arc(ui_in.at.x, ui_in.at.y, 42, 5, 0, 1, fade(C_INK, .5f)); ui_arc(ui_in.at.x, ui_in.at.y, 42, 5, 0, clamp01(t), C_PINK); }
  if (edgePull > 0) { const float k = edgePull, on = k >= 1 ? 1.f : 0.f, r = 25 + 3 * on, x = -r + (r + 20) * out3(k), y = std::max(40.f, std::min(500.f, ui_in.start.y)); ui_disc(x, y, r + 2, fade(blend(C_LINE, C_PINK, on), .95f)); ui_disc(x, y, r, fade(blend(C_PANEL, C_PINK, on), .97f)); ui_icon(I_BACK, x, y, 26, fade(blend(C_PAPER, C_INK, on), clamp01(k * 1.6f))); } }
void ui_close() { // the corners of the viewfinder around the chosen thing come last
  while (!grps.empty()) ui_pop(); while (!clips.empty()) ui_unclip(); if (ui_in.down && !pressed_ && aim_) for (const Reg& r : regs) if (holds(r, ui_in.at)) take(r.id, r.b, r.finger); /* what was there in the picture before is gone */ aim(); touches();
  if (markSeen && ui_in.pad) { markT += ui_in.dt; ui_corners(mark.in(-5 - 2.f * std::max(0.f, 1 - markT * 7) + 5 * markKick), C_PINK); } else markOn = false;
  navigate(); if (!ui_in.touch) pressed_ = 0; flush(); regsWas = regs; }
'''+s[b:]
open(p,'w',encoding='utf-8').write(s); print('vui.cpp ok')
