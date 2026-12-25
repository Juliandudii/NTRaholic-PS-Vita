"""e25: capsules put right, the scratch card as a drawn ticket"""
import sys,re; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
P='/home/user/ntraholic-vita-port/port/'
# ---- the room corner in full height, plank ends that run from seam to seam
f='art/tabletop.py'
sub(f,'''"""The corner of the room where the capsule machine stands, 280 x 392; the machine's drawing is laid on it at (46, 28)."""
    w, h, cx, cy = 280, 392, 140, 206;''','''"""The corner of the room where the capsule machine stands, 280 x 466; the machine's drawing is laid on it at (46, 70)."""
    w, h, cx, cy = 280, 466, 140, 248;''')
sub(f,'''    for x, y in ((30, 330), (96, 352), (214, 366), (236, 300), (60, 288), (150, 386)): s.ink([(x, y), (x + 22, y - 11)], SEAM, inside=k, smooth=False)  # where one plank ends and the next begins''','''    for x, i in ((34, 4), (96, 6), (206, 3), (230, 6), (70, 1), (158, 8), (20, 7), (120, 9)): y = cy + 11 + i * 22 - cx / 2 + x / 2; s.ink([(x, y), (x + 22, y - 11)], SEAM, inside=k, smooth=False)  # where one plank ends and the next begins''')
sub(f,'(((d > 400) & (d < 440)) | (d > 456))','(((d > 442) & (d < 482)) | ((d > 498) & (d < 560)))')
sub(f,'for e, r in (("", 44), ("_s", 13))}','for e, r in (("", 58), ("_s", 13))}')
i=open(P+f).read(); a=i.index('JOBS = {"tt_corner"'); i=i[:a]+'''def ticket():
    """The scratch card, 476 x 466: what is printed on it, without its texts and without the silver; its nine fields lie at (52, 100)."""
    w, h = 476, 466; s = Sheet(w, h); m = s.rect(1, 1, w - 2, h - 2); [m.__iand__(~s.oval(x, y, 5, 5)) for x in range(14, w, 16) for y in (0, h)]; s.part(m, RED[1])  # torn off a roll: little bites along its edges
    a = np.degrees(np.arctan2(s.Y - 330, s.X - w / 2)); head = m & (s.Y < 92); s.fill(head & ((a + 720) % 12 < 6), RED[0]); s.fill(m & (s.Y >= 92), RED[1]); s.fill(m & (s.Y > 414), RED[2]); s.fill(m & (s.X > w - 6) | m & (s.Y > h - 12), RED[2])
    for y, t in ((91, 2), (413, 2)): s.fill(m & (s.Y >= y) & (s.Y < y + t), RED[3])
    def frame(x, y, ww, hh, c, t):                                                    # corners in steps, like the game's windows
        o = s.rect(x, y, ww, hh) & ~s.rect(x, y, 4, 4) & ~s.rect(x + ww - 4, y, 4, 4) & ~s.rect(x, y + hh - 4, 4, 4) & ~s.rect(x + ww - 4, y + hh - 4, 4, 4); q = o.copy()
        for _ in range(t): q &= shifted(q, 1, 0) & shifted(q, -1, 0) & shifted(q, 0, 1) & shifted(q, 0, -1)
        s.fill(o & ~q, c); return o, q
    frame(9, 13, w - 18, h - 26, GOLD[1], 2)
    r = s.poly([(96, 26), (w - 96, 26), (w - 80, 50), (w - 96, 74), (96, 74), (80, 50)]); s.part(r, WHITE[0], (s.Y > 68, WHITE[2]))        # a ribbon for the title
    for q in (1, -1): X = lambda x: x if q > 0 else w - x; s.part(s.poly([(X(96), 74), (X(96), 82), (X(112), 74)]), WHITE[3])
    o, q = frame(40, 88, 396, 324, GOLD[1], 5); s.ink([(40, 92), (40, 408)], smooth=False); s.fill(o & ~q & ((s.X > 430) | (s.Y > 406)), GOLD[2]); s.fill(q, WHITE[1]); s.fill(q & (s.Y < 96), WHITE[2]); s.fill(o & ~shifted(o, 1, 0) | o & ~shifted(o, -1, 0) | o & ~shifted(o, 0, 1) | o & ~shifted(o, 0, -1), PEN)
    for i in (1, 2): s.fill(q & (np.abs(s.X - (52 + i * 124)) < 1), WHITE[2]); s.fill(q & (np.abs(s.Y - (100 + i * 100)) < 1), WHITE[2])
    s.at = (0, 0); return s


'''+i[a:]; i=i.replace('JOBS = {"tt_corner": corner_,','JOBS = {"tt_corner": corner_, "tt_ticket": ticket,',1); open(P+f,'w').write(i)
f='art/goods.py'
sub(f,'(("", 1), ("_m", 1.6), ("_b", 2.2))}','(("", 1), ("_m", 1.6), ("_b", 3))}')
sub(f,'**{"lk_" + n: (lambda f=f: one(f)) for n, f in LUCK.items()}','**{"lk_" + n + e: (lambda f=f, k=k: one(f, k)) for n, f in LUCK.items() for e, k in (("", 1.27), ("_s", .7))}')
sub(f,'bolt=bolt, tick=tick,','play=lambda s: s.part(s.poly([(9, 3), (38, 22), (9, 41)]), WHITE[0]), pause=lambda s: [s.part(s.rect(x, 4, 11, 36), WHITE[0]) for x in (7, 26)], skip=lambda s: skip(s), back=lambda s: skip(s, -1), eye=eye_, bolt=bolt, tick=tick,')
sub(f,'SMALL = dict(','''def skip(s, d=1):
    X = lambda x: x if d > 0 else 44 - x; [s.part(s.poly([(X(a), 8), (X(a + 15), 22), (X(a), 36)]), WHITE[0]) for a in (3, 18)]; s.part(s.rect(min(X(33), X(39)), 8, 6, 28), WHITE[0])


def eye_(s): m = s.blob([(1, 22, 1), (12, 11), (32, 11), (43, 22, 1), (32, 33), (12, 33)]); s.part(m, WHITE[0]); s.part(s.oval(22, 22, 8, 8), BLUE[0]); s.fill(s.oval(22, 22, 4, 4), PEN)


SMALL = dict(''')
# ---- shared: steps of a level, and signs that wait
sub('engine/skin.h','void sk_edge(Area b, float a);','void sk_steps(float x, float y, int n, int most, Ink on, Ink off, Ink edge, float a, float w = 16, float h = 10, float gap = 4); /* a row of small fields, n of them filled */ void sk_edge(Area b, float a);')
m=open(P+'engine/money.cpp').read(); a=m.index('static void levels('); b=m.index('\n',a)+1; m=m[:a]+m[b:]; m=m.replace('levels(','sk_steps('); open(P+'engine/money.cpp','w').write(m)
sub('engine/skin.cpp','void sk_edge(Area b, float a) {','void sk_steps(float x, float y, int n, int most, Ink on, Ink off, Ink edge, float a, float w, float h, float gap) { for (int k = 0; k < most; k++) { const Area b{roundf(x + k * (w + gap)), roundf(y), w, h}; ui_rect(b, fade(edge, a)); ui_rect(b.in(2), fade(k < n ? on : off, a)); } }\nvoid sk_edge(Area b, float a) {')
sub('engine/life.h','void feat(const char* what, int n = 1);','void trophy_wait(float seconds); /* a sign that is due doesn\'t come yet: something is about to be opened */ void feat(const char* what, int n = 1);')
sub('engine/life.cpp','static Area sign{0, 0, 0, 0}; Area trophy_area()','static double signFrom; void trophy_wait(float seconds) { signFrom = ui_in.now + seconds; } static Area sign{0, 0, 0, 0}; Area trophy_area()')
sub('engine/life.cpp','if (!wonAt) { if (story_on() || covered() || lens_on()) return;','if (!wonAt) { if (story_on() || covered() || lens_on() || ui_in.now < signFrom) return;')
sub('engine/life.cpp','const Area b{roundf(480 - w / 2), roundf(y), w, 78}; sign = b;','const bool apps = phone_apps() && page_any(); const Area b{roundf(apps ? 40 : w < 356 ? 362 : 480 - w / 2), roundf(apps ? y - 8 : y), w, 78}; /* beside an app it stands at the left, so the phone stays free; at home beside the energy */ sign = b;')
sub('engine/life.cpp','fx_burst(FX_CONFETTI, {480, 60}, 34, 1.2f);','fx_burst(FX_CONFETTI, {phone_apps() && page_any() ? 200.f : 520.f, 60}, 34, 1.2f);')
# ---- the capsule page
f='engine/capsules.cpp'
sub(f,'const float x = 46 + (k ? (float)(k % 2) * 2 - 1 : 0), y = 28;','const float x = 46 + (k ? (float)(k % 2) * 2 - 1 : 0), y = 70;')
sub(f,'lay(C[(8 - turn) & 7], x + 64 - 28, y + 197.f - 38 - 12);','lay(C[turn], x + 36, y + 187);')
sub(f,'const Area card{36 + (1 - in) * -36, 20, 552, 502};','const Area card{36 + (1 - in) * -36, 14, 552, 490};')
sub(f,'const Area pic{o.x, o.y, 280, 478}; ui_clip(pic); room({o.x, o.y + 42}, in, clock); ui_rect({o.x, o.y, 140, 43}, ink(0xECE9E2, in)); ui_rect({o.x + 140, o.y, 140, 43}, ink(0xE2E0DC, in)); ui_rect({o.x + 139.5f, o.y, 1, 43}, ink(0x222034, in)); ui_unclip(); sk_edge(pic, in);','const Area pic{o.x, o.y, 280, 466}; room(o, in, clock); sk_edge(pic, in);')
sub(f,'const V2 cm{o.x + 46 + 64, o.y + 42 + 28 + 185}, slot{o.x + 46 + 25, o.y + 42 + 28 + 210}, hole{o.x + 46 + 135, o.y + 42 + 28 + 226};','const V2 cm{o.x + 110, o.y + 295}, slot{o.x + 69, o.y + 281}, hole{o.x + 180, o.y + 294};')
sub(f,'const Area shelf{cx - 66, card.y + 58, 132, 132};','const Area shelf{cx - 86, card.y + 58, 172, 172};')
sub(f,'x = 40 * sinf(w), z = 40 * cosf(w);','x = 35 * sinf(w), z = 35 * cosf(w);')
sub(f,'ui_text(UF_BOLD, 60, stage.x, stage.y + 22, "?"','ui_text(UF_BOLD, 80, stage.x, stage.y + 29, "?"')
sub(f,'24, 540, fade(K_WHITE, in)','24, 528, fade(K_WHITE, in)')
sub(f,'  const bool shown = st == IDLE || st == OPEN; std::string name','  if (st > IDLE && st < OPEN) trophy_wait(1.6f); const bool shown = st == IDLE || st == OPEN; std::string name')
# ---- the scratch card
f=P+'engine/lucky.cpp'; s=open(f).read()
def rep(a,b,new):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); i=s.index(a); j=s.index(b,i+1) if b else len(s); s=s[:i]+new+s[j:]
def one(a,new):
    global s; assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,new)
one('struct Kind { const char* name; int pay; float chance; Ink c; }; struct Crumb { float x, y, vx, vy, t, s; };','struct Kind { const char *name, *pic; int pay; float chance; }; struct Crumb { float x, y, vx, vy, t; int tone; };')
rep('static const Kind KIND[5]','\nstatic const Area T{','static const Kind KIND[5] = {{"crowns", "lk_crown", 500, .004f}, {"bells", "lk_bell", 100, .03f}, {"clovers", "lk_clover", 50, .08f}, {"stars", "lk_star", 30, .12f}, {"hearts", "lk_heart", 20, .17f}};')
one('static Texture *coat, *grain;','static Texture *coat, *grain, *edge; /* the silver, its light pattern, and the dark line around what is left of it */')
one('t->dyn = t->alpha8 = true;','t->dyn = t->alpha8 = true; t->filter = 0;')
rep('static void silver() {','static void count(int i)','''static float gone_[9]; static uint8_t* row(Texture* t, int y) { return &t->pix[(size_t)(MH - 1 - y) * MW]; }
static void touched(int x0, int x1, int y0, int y1) { // something of the silver has changed there: the line around it moves along, and the rows go to the graphics chip
  x0 = std::max(0, x0 - 1); x1 = std::min((int)MW - 1, x1 + 1); y0 = std::max(0, y0 - 1); y1 = std::min((int)MH - 1, y1 + 1); for (int y = y0; y <= y1; y++) { const uint8_t *c = row(coat, y), *up = y ? row(coat, y - 1) : nullptr, *low = y < MH - 1 ? row(coat, y + 1) : nullptr; uint8_t* e = row(edge, y); for (int x = x0; x <= x1; x++) e[x] = c[x] && !(x && c[x - 1] && x < MW - 1 && c[x + 1] && up && up[x] && low && low[x]) ? 255 : 0; }
  for (Texture* t : {coat, grain, edge}) { t->pixDirty = true; t->dy0 = std::min(t->dy0, MH - 1 - y1); t->dy1 = std::max(t->dy1, MH - y0); } }
static void silver() { // a new layer: a field for each symbol, with bands of light and a grid of dots on it
  layer(coat, "Scratch layer"); layer(grain, "Scratch pattern"); layer(edge, "Scratch edge"); for (int y = 0; y < MH; y++) { uint8_t *c = row(coat, y), *g = row(grain, y); const int v = y % 50, w = v < 25 ? v - 4 : 45 - v; for (int x = 0; x < MW; x++) { const int u = x % 62, h = u < 31 ? u - 4 : 57 - u; const bool in = w >= 0 && h >= 0 && w + h >= 3; c[x] = in ? 255 : 0; const int d = (x + y) % 74; g[x] = in && (d < 13 || (d >= 18 && d < 22) || (x % 6 == 2 && y % 6 == 2)) ? 255 : 0; } }
  for (int i = 0; i < 9; i++) share[i] = gone_[i] = 0, open_[i] = false; ready_ = shownWin = false; crumbs.clear(); touched(0, MW, 0, MH); }
''')
one('sum += coat->pix[(size_t)(MH - 1 - y) * MW + x]; share[i] = 1 - (float)sum / (255.f * 44 * 56 * .985f); }','sum += coat->pix[(size_t)(MH - 1 - y) * MW + x]; share[i] = 1 - (float)sum / (255.f * 2256); }')
rep('static bool rub(V2 a, V2 b, float r) {','static void finish()','''static bool rub(V2 a, V2 b, float r) { // takes the silver away along a line; true: there was some
  const float len = hypotf(b.x - a.x, b.y - a.y); const int n = std::max(1, (int)(len / 5)); bool any = false; int lo = MH, hi = 0, le = MW, ri = 0; uint32_t cells = 0; for (int i = 0; i <= n; i++) { const float px = (a.x + (b.x - a.x) * i / n - R.x) / 2, py = (a.y + (b.y - a.y) * i / n - R.y) / 2; const int x0 = std::max(0, (int)(px - r - 1)), x1 = std::min((int)MW - 1, (int)(px + r + 1)), y0 = std::max(0, (int)(py - r - 1)), y1 = std::min((int)MH - 1, (int)(py + r + 1)); if (x0 > x1 || y0 > y1) continue; for (int y = y0; y <= y1; y++) { const float dy = y + .5f - py; uint8_t *c = row(coat, y), *g = row(grain, y); for (int x = x0; x <= x1; x++) { if (!c[x]) continue; const float dx = x + .5f - px, q = dx * dx + dy * dy, e = r - 1.7f * part(life_mix((uint32_t)x, (uint32_t)y, 5)); if (q < e * e) { any = true; c[x] = g[x] = 0; } } }
    lo = std::min(lo, y0); hi = std::max(hi, y1); le = std::min(le, x0); ri = std::max(ri, x1); for (int q : {x0, x1}) for (int w : {y0, y1}) cells |= 1u << (w / 50 * 3 + q / 62); } if (any) touched(le, ri, lo, hi); for (int i = 0; i < 9; i++) if (cells >> i & 1) count(i); return any; }
static void melt(int i, int step) { // the rest of a field falls off grain by grain
  gone_[i] += step / 255.f; const int x0 = i % 3 * 62, y0 = i / 3 * 50; bool left = false; for (int y = y0; y < y0 + 50; y++) { uint8_t *c = row(coat, y) + x0, *g = row(grain, y) + x0; for (int x = 0; x < 62; x++) if (c[x]) { if (part(life_mix((uint32_t)x, (uint32_t)y, 77)) < gone_[i]) c[x] = g[x] = 0; else left = true; } } touched(x0, x0 + 61, y0, y0 + 49); if (!left) { open_[i] = true; share[i] = 1; } }
static void symbol(int k, float x, float y, float a, bool small = false) { char n[16]; snprintf(n, sizeof n, "%s%s", KIND[k].pic, small ? "_s" : ""); sk_px(n, x, y, a); }
''')
rep('static void ticket(float a) {','void page_lucky(float in)','''static void ticket(float a) { if (Sprite* s = port_sprite("tt_ticket"); s && s->tex) ui_sprite(s, T, fade(~0u, a)); ui_text(UF_BOLD, 32, T.mid().x, T.y + 61, "Three of a kind", ink(0xA03A45, a), MID); symbol(2, T.x + 48, T.y + 50, a); symbol(0, T.r() - 48, T.y + 50, a); const int k = ui_calm ? 0 : (int)(fmod(ui_in.now, 3) * 4); for (int s = 0; s < 2; s++) for (int i = 0; i < 9; i++) { const Area b{s ? T.r() - 29 : T.x + 19, T.y + 112 + i * 34.f, 10, 10}; ui_rect(b, ink(0x6B2737, a)); ui_rect(b.in(2), (i + k) % 3 ? ink(0xC07F2C, a) : ink(0xF7E08A, a)); } } // small lamps beside its fields
''')
i=s.index('  sk_back(.5f, in); const float slide = ui_calm'); j=s.index('  // the phone\n'); s=s[:i]+'''  sk_back(.5f, in); const float slide = ui_calm ? 1 : out3(clamp01((float)(now - boughtAt) / .4f)), dy = roundf((1 - in) * 60 + (now - boughtAt < .4 ? (1 - slide) * -40 : 0)); ui_push(T.mid(), 1, {0, dy}); ticket(in); int marked = 0; for (int i = 0; i < 9; i++) marked += wins >= 0 && field[i] == wins && open_[i]; const bool won = wins >= 0 && marked == 3, blink = !ui_calm && fmod(now, .5) > .25;
  for (int i = 0; i < 9; i++) { const Area c = cell_of(i).in(5); const Kind& k = KIND[field[i]]; const bool hot = won && field[i] == wins; if (hot) ui_rect(c, blink ? ink(0xF7E08A, in) : ink(0xFDF3C6, in)); if (share[i] > .02f || open_[i]) { const float z = open_[i] && !ui_calm ? ui_spring(uid("sym", (uint32_t)i), 1, 320, 12) : 1; ui_push({c.mid().x, c.y + 38}, z); symbol(field[i], c.mid().x, c.y + 36, in * (ready_ && prize && !hot ? .3f : 1)); ui_pop(); ui_text(UF_BOLD, 17, c.mid().x, c.b() - 6, money_text(k.pay), fade(K_DARK, in * (ready_ && prize && !hot ? .4f : 1)), MID); } }
  if (state < 2 || !ready_) { ui_pic(layer(coat, ""), R, ink(0xC5C7D2, in)); ui_pic(layer(grain, ""), R, ink(0xF1F1F6, in)); ui_pic(layer(edge, ""), R, ink(0x6D6D7B, in)); }
  if (won) for (int i = 0; i < 9; i++) if (field[i] == wins) ui_step_ring(cell_of(i).in(3), 2, 4, ink(0xD25151, in)); // where a finger or the coin rubs
'''+s[s.index('  static V2 last; static bool on;'):s.index('  for (Crumb& c : crumbs)')]+'''  for (Crumb& c : crumbs) { c.t += dt; c.vy += 700 * dt; c.x += c.vx * dt; c.y += c.vy * dt; } crumbs.erase(std::remove_if(crumbs.begin(), crumbs.end(), [](const Crumb& c) { return c.t > .8f; }), crumbs.end()); static const Ink TONE[3] = {ink(0xF1F1F6), ink(0xC5C7D2), ink(0x9D9DAA)}; for (const Crumb& c : crumbs) { const float w = c.tone ? 4 : 6; ui_rect({roundf(c.x / 2) * 2, roundf(c.y / 2) * 2, w, w}, fade(TONE[c.tone], in)); } if (act || (on && state == 1)) sk_px("tr_merge", tip.x, tip.y, in);
  static double pressed; const bool can = g->f_money >= CARD; bool buy = false, poor = false, show = false; const float base = T.b() - 23; if (state < 2) { ui_text(UF_BOLD, 16, T.x + 28, base, "Day " + std::to_string(day), ink(0xF7E08A, in)); ui_text(UF_BOLD, 16, T.r() - 28, base, money_text(CARD), ink(0xF7E08A, in), RIGHT); }
  if (!state) { const Area b{T.mid().x - 150, 212, 300, 136}; sk_box(b, K_WHITE, K_NAVY, in, 8, 2.5f, 1); ui_text(UF_BOLD, 22, b.mid().x, b.y + 42, "Today's card", fade(K_TITLE, in), MID); const Area q{b.x + 24, b.y + 62, b.w - 48, 52}; const bool f = ui_finger; ui_finger = true; buy = sk_button(uid("card"), q, "Buy it for " + money_text(CARD), SK_YES, can, in, 0, 20, "ic_coin"); poor = !can && ui_item(uid("card poor"), q).hit; ui_finger = f; }
  else if (state == 1) ui_text(UF_BOLD, 17, T.mid().x, base, ui_pads ? "Hold the button to rub" : "Rub the silver off", fade(K_WHITE, in), MID); else { const float q = clamp01((float)(now - doneAt - .15) / .3f), z = ui_calm ? 1 : .7f + .3f * out_back(q, 2.4f); const std::string w = prize ? "Three " + std::string(KIND[wins].name) + ": " + money_text(prize) + "!" : !nL[L_BLANKS] ? "The seventh blank: a token for the capsules!" : "Not today. The next card is out tomorrow."; ui_push({T.mid().x, base - 5}, z, {0, 0}, q); ui_text(UF_BOLD, prize ? 23 : 17, T.mid().x, base + (prize ? 2 : 0), w, prize || !nL[L_BLANKS] ? ink(0xF7E08A, in) : fade(K_WHITE, in), MID); ui_pop(); } ui_pop();
'''+s[j:]
one('''crumbs.push_back({tip.x + (part(h) - .5f) * 26, tip.y + (part(h * 3) - .5f) * 20, (part(h * 5) - .5f) * 190, -40 - 130 * part(h * 7), 0, 2.2f + 2.6f * part(h * 11)});''','''crumbs.push_back({tip.x + (part(h) - .5f) * 26, tip.y + (part(h * 3) - .5f) * 20, (part(h * 5) - .5f) * 190, -40 - 130 * part(h * 7), 0, (int)(h >> 11) % 3});''')
i=s.index('  // the phone\n'); j=s.index('  if (front && now - pressed > .3) {'); s=s[:i]+'''  // the phone
  const Area s = app_page(in); const Ink head = ink(0xCF5650), tint = ink(0xF7E08A); float y = s.y + 54; const float rh = 52; for (int k = 0; k < 5; k++, y += rh) { const Area b{s.x, y, s.w, rh}; ui_come((float)k, {40, 0}); if (state == 2 && k == wins) ui_rect(b, tint); ui_rect({b.x, b.b() - 2, b.w, 2}, ink(0xBDBDBD)); for (int i = 0; i < 3; i++) symbol(k, b.x + 32 + i * 40, b.mid().y - 1, 1, true); ui_text(UF_BOLD, 21, b.r() - 18, b.mid().y + 7, money_text(KIND[k].pay), K_PRICE, RIGHT); ui_pop(); }
  const Area b{s.x, y, s.w, 86}; ui_rect(b, ink(0xE9E9EC)); ui_rect({b.x, b.b() - 2, b.w, 2}, ink(0xBDBDBD)); ui_text(UF_BOLD, 17, b.x + 16, b.y + 26, "Blanks", K_DARK); sk_steps(b.r() - 16 - BLANKS * 24 + 6, b.y + 11, nL[L_BLANKS], BLANKS, ink(0xEAB54A), ink(0xFFFFFF), ink(0x6D6D7B), 1, 18, 18, 6); ui_para(UF_TEXT, 15, {b.x + 16, b.y + 38, b.w - 32, 0}, "The seventh card without a win brings a token for the capsules.", ink(0x6A6A6A), 19, LEFT, true, 2);
  const Area q{s.x + 16, b.b() + 8, s.w - 32, 44}; if (state == 1) show = sk_tap(uid("show all"), q, "Show everything", head, !ready_, 17); else ui_text(UF_TEXT, 16, s.mid().x, q.mid().y + 6, nL[L_CARDS] ? "Won so far: " + money_text(nL[L_WON]) + " with " + std::to_string(nL[L_CARDS]) + (nL[L_CARDS] == 1 ? " card" : " cards") : "One card a day", ink(0x6A6A6A), MID, s.w - 24); const bool back = app_head("Lucky", head, money_text(g->f_money), true);
'''+s[j:]
one('24, 532, fade(K_WHITE, in)','24, 528, fade(K_WHITE, in)')
open(f,'w').write(s); print(len(s))
