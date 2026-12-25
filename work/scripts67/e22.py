"""e22: tasks, trophies, the morning report and the trophy's sign in the game's own manner"""
import sys,re; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
P='/home/user/ntraholic-vita-port/port/'
# ---- two more drawings: the red seal of a stamp, a list and a chart as small signs
f='art/goods.py'
sub(f,'''SMALL = dict(''','''def seal(s):
    """The print of a stamp: a double ring and a heart in red ink, a little of it missing."""
    r = s.oval(22, 22, 21, 21) & ~s.oval(22, 22, 18.4, 18.4) | s.oval(22, 22, 16.6, 16.6) & ~s.oval(22, 22, 15.4, 15.4) | s.blob([(22, 15), (28, 11.5), (33, 16), (31, 23), (22, 32, 1), (13, 23), (11, 16), (16, 11.5)]); r &= ~(s.oval(36, 9, 2.2, 1.2) | s.oval(8, 34, 1.4, 2.4) | s.oval(26, 26, 1.6, .9)); s.fill(r, RED[1])


def chart(s):
    m = s.rect(3, 5, 38, 34); s.part(m, WHITE[0], (s.rect(3, 34, 38, 5), WHITE[1]))
    for x, h in ((9, 9), (18, 15), (27, 22)): s.part(s.rect(x, 34 - h, 7, h), BLUE[1])


def sheet_(s):
    m = s.rect(7, 4, 30, 37); s.part(m, WHITE[0], (s.rect(32, 4, 5, 37), WHITE[1]))
    for y in (12, 20, 28): s.fill(s.rect(17, y, 15, 3.4), GREY[2] if "GREY" in globals() else PEN); s.fill(s.rect(11, y, 3.4, 3.4), RED[1])


SMALL = dict(chart=chart, list=sheet_, ''')
s=open(P+f).read(); assert '**{"fx_" + n:' in s; s=s.replace('''JOBS = {**{"ic_" + n:''','''JOBS = {"it_seal": lambda: one(seal, 1.35), **{"ic_" + n:''',1); open(P+f,'w').write(s)
# ---- weather's view for others, and as wide as they like
f='engine/weather.cpp'
sub(f,'static void view(Area b, int k, int time, float t) {','void sky_view(Area b, int k, int time) { const float t = (float)fmod(ui_in.now, 3600);'); sub(f,'view(sky, k, time, t);','sky_view(sky, k, time);')
sub(f,'''sk_px("town0", b.mid().x, b.b() - 50, 1, far); if (time >= 2) sk_px("town0_lit", b.mid().x, b.b() - 50, 1, blend(far, ink(0xF7CF6A), .6f)); sk_px("town1", b.mid().x, b.b() - 42, 1, near); if (time >= 2) sk_px("town1_lit", b.mid().x, b.b() - 42, 1, ink(0xF7CF6A));''','''auto town = [&](const char* name, float y, Ink c) { bool m = false; for (float x = b.x + 152; x - 152 < b.r(); x += 304, m = !m) sk_px(name, x, y, 1, c, m); }; town("town0", b.b() - 50, far); if (time >= 2) town("town0_lit", b.b() - 50, blend(far, ink(0xF7CF6A), .6f)); town("town1", b.b() - 42, near); if (time >= 2) town("town1_lit", b.b() - 42, ink(0xF7CF6A));''')
sub(f,'for (int i = 0; i < 18; i++) if ((int)(t * 1.5f + i * 3) % 7) ui_rect({b.x + 2 * roundf(h1(i + 20) * 148)','for (int i = 0; i < 18; i++) if ((int)(t * 1.5f + i * 3) % 7) ui_rect({b.x + 2 * roundf(h1(i + 20) * (b.w / 2 - 4))')
sub(f,'(float)fmod(h1(i) * 190 + t * 420, 190) - 16; ui_rect({b.x + 2 * roundf((h2(i) * 320 - y * .1f) / 2)','(float)fmod(h1(i) * 190 + t * 420, 190) - 16; ui_rect({b.x + 2 * roundf((h2(i) * (b.w + 16) - y * .1f) / 2)')
sub(f,'b.x + (float)fmod(h2(i) * 330 + t * 40, 330) - 13','b.x + (float)fmod(h2(i) * (b.w + 26) + t * 40, b.w + 26) - 13')
sub('engine/life.h','void sky_icon(int sky, float x, float y, float size, float a, bool night = false);','void sky_icon(int sky, float x, float y, float size, float a, bool night = false); void sky_view(Area b, int sky, int time); /* the town under it */')
# ---- skin: a button of an app, a bar on white
sub('engine/skin.h','float sk_line(Area b, const char* pic','void sk_tag(Area b, const std::string& text, Ink c, float a, float px = 16); /* a flat button on the white of an app */ void sk_level(Area b, float part, Ink c); /* a bar there */ float sk_line(Area b, const char* pic')
sub('engine/skin.cpp','float sk_line(Area b, const char* pic','''void sk_tag(Area b, const std::string& text, Ink c, float a, float px) { b = {roundf(b.x), roundf(b.y), roundf(b.w), roundf(b.h)}; const Ink low = fade(blend(c, K_BLACK, .34f), a); ui_step(b, 2, 2, low, low); ui_step({b.x, b.y, b.w, b.h - 3}, 2, 2, fade(c, a), fade(c, a)); ui_text(UF_BOLD, px, b.mid().x, b.mid().y + px * .35f - 1, text, fade(K_WHITE, a), MID, b.w - 12); }
void sk_level(Area b, float part, Ink c) { b = {roundf(b.x), roundf(b.y), roundf(b.w), roundf(b.h)}; ui_rect(b, ink(0x8F8F8F)); const Area i = b.in(1); ui_rect(i, ink(0xDCDCDC)); const float w = roundf(i.w * clamp01(part)); if (w > 0) { ui_rect({i.x, i.y, w, i.h}, c); ui_rect({i.x, i.y, w, 2}, blend(c, K_WHITE, .4f)); } }
float sk_line(Area b, const char* pic''')
# ---- life.cpp
f=P+'engine/life.cpp'; s=open(f).read()
def rep(a,b,new):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); i=s.index(a); j=s.index(b,i+1); s=s[:i]+new+s[j:]
def one(o,n):
    global s; assert s.count(o)==1,(s.count(o),o[:80]); s=s.replace(o,n)
i=s.index('static const Task TASKS[]'); j=s.index('enum { TASK_N',i); t=s[i:j]; pics=iter('gear_bag tr_ride1 tr_far tr_walk tr_photo tr_crop25 tr_crop1 tr_kinds tr_purr tr_cat1 it_pad tr_trade it_lantern it_dumbbell it_ficus it_sky it_ticket it_record it_disk'.split()); t=re.sub(r'\bI_[A-Z0-9]+\b',lambda m:'"'+next(pics)+'"',t); assert next(pics,None) is None; s=s[:i]+t+s[j:]
one('struct Task { const char *text, *what; int goal, pay; char32_t icon; bool (*can)(State*); };','struct Task { const char *text, *what; int goal, pay; const char* pic; bool (*can)(State*); };')
i=s.index('static const Trophy TR[]'); j=s.index('enum { TR_N',i); s=s[:i]+re.sub(r', I_[A-Z0-9]+\b','',s[i:j])+s[j:]; one('int64_t goal; char32_t icon; int rank; }','int64_t goal; int rank; }')
rep('void page_tasks(float in) {','// ---- trophies: over all games','''void page_tasks(float in) { // three rows on the phone, the stamp card beside it
  State* g = game_now(); if (!g || !phone_apps()) { if (page_front()) page_close(); return; } tasks_today(g); sk_back(.45f, in); const Area s = app_page(in); const Ink head = ink(0xDE7C9C), tint = ink(0xFBE3EA); int paid = 0;
  float y = s.y + 54; const float rh = 112; for (int k = 0; k < 3; k++, y += rh) { const Task& t = TASKS[nTask[1 + 2 * k] % TASK_N]; const int st = nTask[2 + 2 * k], n = std::min(t.goal, feat_today(t.what)); paid += st == 2; const Area b{s.x, y, s.w, rh}; ui_come((float)k, {0, 34}); const Item it = sk_row(uid("task", (uint32_t)k), b, st == 1, tint, st == 1); const float a = st == 2 ? .45f : 1;
    sk_frame({b.x + 12, b.y + 14, 60, 60}, t.pic, a); ui_para(UF_BOLD, 17, {b.x + 84, b.y + 13, b.w - 96, 0}, t.text, fade(K_DARK, a), 21, LEFT, true, 2);
    if (st == 1) { const float w = ui_calm ? 0 : .5f + .5f * sinf((float)fmod(ui_in.now, 100) * 5); sk_tag({b.x + 84, b.y + 62, b.w - 98, 36}, "Collect " + money_text(t.pay), blend(head, ink(0xEE4072), w), 1, 17); }
    else if (st == 2) { sk_px("ic_tick", b.x + 95, b.y + 80); ui_text(UF_TEXT, 16, b.x + 112, b.y + 86, "Collected", ink(0x4F8A3C)); }
    else { sk_level({b.x + 84, b.y + 74, b.w - 164, 12}, ui_ease(uid("task bar", (uint32_t)k), (float)n / (float)t.goal, 7), head); ui_text(UF_BOLD, 15, b.r() - 14, b.y + 86, std::to_string(n) + "/" + std::to_string(t.goal), ink(0x777777), RIGHT); }
    if (st == 2) { const float z = ui_calm ? 1 : clamp01((float)(ui_in.now - paidAt[k]) / .26f); if (z > 0) { const V2 m{b.r() - 42, b.y + 74}; ui_push(m, 2.4f - 1.4f * z * z, {0, 0}, z); sk_px("it_seal", m.x, m.y); ui_pop(); } } ui_pop(); ui_pop(); if (it.hit) { const V2 m = b.mid(); play_sound(BL_LAND); life_pay(collect(k), m); fx_burst(FX_HEART, m, 7); } }
  sk_px("ic_gift", s.x + 28, y + 36); ui_text(UF_BOLD, 16, s.x + 48, y + 33, "All three in one day", K_DARK); ui_text(UF_TEXT, 16, s.x + 48, y + 54, money_text(ALL3) + " more and a stamp", ink(0x777777)); const bool back = app_head("Tasks", head, std::to_string(paid) + "/3");
  const Area c{84 + (1 - in) * -24, 92, 456, 336}; sk_window(c, "Stamp card", in); ui_text(UF_TEXT, 16, c.x + 20, c.y + 60, "One stamp for every day with all three tasks done", fade(K_MIST, in));
  const int have = nTask[7]; const bool fresh = ui_in.now - stampAt < 1.4 && ui_in.now > stampAt - .5; const int show = fresh && !have ? STAMPS : have; for (int i = 0; i < STAMPS; i++) { const Area q{c.x + 34 + (i % 4) * 101 + (i > 3 ? 50.f : 0), c.y + 80 + (i / 4) * 98.f, 86, 86}; sk_frame(q, nullptr, in); const V2 m = q.mid(); if (i >= show) { if (i == STAMPS - 1) sk_px("tr_toy1", m.x, m.y, in); else ui_text(UF_BOLD, 26, m.x, m.y + 9, std::to_string(i + 1), ink(0xBDBDC6, in), MID); } else { const float z = i == show - 1 && !ui_calm ? clamp01((float)(ui_in.now - stampAt) / .24f) : 1; if (z > 0) { ui_push(m, 2.6f - 1.6f * z * z, {0, 0}, z * in); sk_px("it_seal", m.x + (float)(i * 7 % 5 - 2) * 2, m.y + (float)(i * 3 % 5 - 2) * 2); ui_pop(); } } }
  static bool thud; if (fresh && ui_in.now > stampAt + .2 && !thud) { thud = true; play_sound(BL_LAND, .8f, 1.3f); if (!have) { play_sound(BL_FAN); fx_burst(FX_CONFETTI, c.mid(), 40, 1.3f); } } if (!fresh) thud = false; ui_text(UF_BOLD, 17, c.mid().x, c.b() - 26, "A full card: " + money_text(FULL_CARD) + " and a token for the capsules", fade(K_YELLOW, in), MID, c.w - 30); if (back) page_close(); sk_hints(tasks_done() ? "{ok} Collect    {back} Back" : "{back} Back", 24, 528, fade(K_WHITE, in), ink(0, .8f), LEFT); }

''')
rep('static void medal(int i, float x','static Area sign{0, 0, 0, 0};','''static std::string tr_pic(int i, bool big = false) { return std::string("tr_") + TR[i].id + (big ? "_b" : ""); } static void plate(int i, Area b, float a, bool has, bool big = false) { // its picture on a plate with an edge of bronze, silver or gold; what isn't won yet is only a shadow
  b = {roundf(b.x), roundf(b.y), b.w, b.h}; const int k = TR[i].rank; const float w = big ? 5 : 3; ui_rect(b, fade(has ? RANK2[k] : ink(0x9C9CA6), a)); ui_rect({b.x, b.y, b.w - 1, b.h - 1}, fade(has ? RANK[k] : ink(0xB6B6BE), a)); ui_rect(b.in(w), has ? ink(0xF7F7F7, a) : ink(0xDADADF, a)); sk_px(tr_pic(i, big).c_str(), b.mid().x, b.mid().y, a * (has ? 1 : .2f), has ? ~0u : K_BLACK); }
''')
i=s.index('w = std::min(560.f, tw + 122); Area b{480 - w / 2, y, w, 76}; sign = b;'); j=s.index('void page_trophies(float in)',i); s=s[:i]+'''w = std::min(560.f, tw + 116); const Area b{roundf(480 - w / 2), roundf(y), w, 78}; sign = b; sk_box(b, RANK[TR[i].rank], K_NAVY, a, 8, 2.5f, .97f);
  const float z = ui_calm ? 1 : clamp01((t - .3f) / .24f); if (z > 0) { ui_push({b.x + 41, b.mid().y}, 1.9f - .9f * z * z, {0, 0}, z); plate(i, {b.x + 12, b.y + 10, 58, 58}, a, true); ui_pop(); } ui_text(UF_BOLD, 21, b.x + 84, b.y + 34, TR[i].name, fade(K_YELLOW, a), LEFT, w - 102); ui_text(UF_TEXT, 16, b.x + 84, b.y + 57, TR[i].text, fade(K_WHITE, a), LEFT, w - 102); }
'''+s[j:]
rep('void page_trophies(float in) {','// ---- the morning report: what','''void page_trophies(float in) { // the cabinet on the phone, the chosen one beside it
  if (!game_now() || !phone_apps()) { if (page_front()) page_close(); return; } static int sel; sk_back(.45f, in); const Area s = app_page(in); int of; const int got = trophies_got(of); const Ink tint = ink(0xF6E3B8);
  const Area q{s.x, s.y + 54, s.w, s.h - 54}; enum { COL = 4 }; const float cw = (s.w - 12) / COL, rh = 74; const float off = roundf(ui_scroll(uid("trophies"), q, (float)((TR_N + COL - 1) / COL) * rh + 8, ink(0x9A9A9A), -5)); if (page_front() && !ui_focused()) ui_focus(uid("trophy", (uint32_t)sel), true);
  for (int i = 0; i < TR_N; i++) { const float x = roundf(s.x + 3 + cw * (i % COL + .5f)), y = q.y + 41 + (i / COL) * rh - off; const Area b{x - 36, y - 36, 72, 72}; const Item it = ui_item(uid("trophy", (uint32_t)i), b, true, false); if (y < q.y - 40 || y > q.b() + 40) continue; if (it.on || (it.hit && !ui_in.pad)) { if (it.hit && sel != i) ui_sound(US_MOVE); sel = i; } if (sel == i) { ui_rect(b, tint); ui_step_ring(b, 2, 2, ink(0xC9962E)); } ui_come((float)(i % COL + i / COL), {0, 16}, {x, y}, .6f); ui_dip(it, b); plate(i, {x - 29, y - 29, 58, 58}, 1, tr_has(i)); ui_pop(); ui_pop(); } ui_scroll_end();
  const bool back = app_head("Trophies", ink(0xCB9A38), std::to_string(got) + "/" + std::to_string(of)); const Trophy& t = TR[sel]; const bool has = tr_has(sel); const Area c{84 + (1 - in) * -24, 112, 456, 292}; sk_window(c, t.name, in); static int was = -1; if (was != sel) { was = sel; ui_spring_set(uid("trophy pop"), .72f, 0); } const float z = ui_spring(uid("trophy pop"), 1, 300, 15);
  const Area p{c.x + 22, c.y + 60, 124, 124}; ui_push(p.mid(), z); plate(sel, p, in, has, true); ui_pop(); static const char* const CUP[] = {"ic_medal0", "ic_medal1", "ic_cup"}; const float x = p.r() + 22; sk_px(CUP[t.rank], x + 10, p.y + 12, in); ui_text(UF_BOLD, 17, x + 28, p.y + 18, RANKS[t.rank], fade(RANK[t.rank], in)); ui_para(UF_TEXT, 18, {x, p.y + 32, c.r() - 20 - x, 0}, t.text, fade(K_WHITE, in), 24, LEFT, true, 3);
  const int64_t n = std::min(t.goal, feat_all(t.what)); const Area b{c.x + 22, c.b() - 76, c.w - 44, 18}; sk_bar(b, ui_ease(uid("trophy bar"), has ? 1.f : (float)n / (float)t.goal, 9), RANK[t.rank], in);
  auto num = [](int64_t v) { std::string s = std::to_string((long long)v); for (int i = (int)s.size() - 3; i > 0; i -= 3) s.insert((size_t)i, ","); return s; }; ui_text(UF_BOLD, 17, b.x, b.b() + 30, has ? "Won" : num(n) + " of " + num(t.goal), fade(has ? K_YELLOW : K_WHITE, in)); if (t.rank == 2) ui_text(UF_TEXT, 16, b.r(), b.b() + 30, "Gold also brings a capsule token", fade(K_MIST, in), RIGHT); if (back) page_close(); sk_hints("{padx} Choose    {back} Back", 24, 528, fade(K_WHITE, in), ink(0, .8f), LEFT); }

''')
one('namespace { struct Line { int kind; char32_t icon; Ink c; std::string text, value; }; }','namespace { struct Line { const char* pic; std::string text, value; }; }')
rep('auto add = [&](char32_t i, Ink c,','void report_open()','''auto add = [&](const char* pic, const std::string& t, const std::string& v = "") { if (lines.size() < 5 && !t.empty()) lines.push_back({pic, t, v}); };
  if (nReport[0] && nReport[0] == g->f_days - 1) { const int d = g->f_money - nReport[1]; if (d) add("tr_rich2", d > 0 ? "Since yesterday morning" : "Spent since yesterday", (d > 0 ? "+" : "-") + money_text(abs(d))); } if (nTask[9] > 0 && nTask[0] == g->f_days) add("tr_card", "Tasks you forgot to collect", "+" + money_text(nTask[9])); const std::string bank = bank_line(), garden = garden_line(), cat = cat_line(); add("tr_interest", bank); add("tr_crop25", garden); add("tr_purr", cat); if (shares_news()) add("tr_trade", "News about " + std::string(shares_news() > 1 ? "two firms" : "a firm") + " in Stocks"); add("it_clipboard", "Three new tasks are on your phone"); }
''')
rep('void page_report(float in) {','// ---- now and then, outside','''void page_report(float in) { // a window with the town in this morning's weather on top
  State* g = game_now(); if (!g) { if (page_front()) page_close(); return; } sk_back(.5f, in); const int k = sky_at(reportDay, 0); const float age = page_age(), rh = 56, h = 156 + lines.size() * rh + 78, y = roundf(271 - h / 2); const bool out = page_leaving(); ui_push({480, 270}, ui_calm ? 1 : out ? .9f + .1f * in : .55f + .45f * out_back(clamp01(age / .38f), 1.5f), {0, 0}, in); const Area b{240, y, 480, h}; sk_window(b, "", 1); const Area sky{b.x + 10, b.y + 10, b.w - 20, 136}; sky_view(sky, k, 0);
  sky_icon(k, b.r() - 86, sky.mid().y - 2 + (ui_calm ? 0 : roundf(2 * sinf((float)fmod(ui_in.now, 3600)))), 114, 1); sk_text(b.x + 26, b.y + 52, 31, "Good morning!", K_WHITE, 1); sk_text(b.x + 26, b.y + 82, 19, std::string(DAYS[weekday(reportDay)]) + ", day " + std::to_string(reportDay), K_WHITE, 1); std::string s = sky_name(k); for (int i = 1; i < 4; i++) if (sky_at(reportDay, i) != k) { s += std::string(i == 1 ? ", " : i == 2 ? ", in the evening " : ", at night "); std::string m = sky_name(sky_at(reportDay, i)); m[0] = (char)tolower(m[0]); s += m + (i == 1 ? " from noon" : ""); break; } sk_text(b.x + 26, b.y + 110, 17, s, K_WHITE, 1);
  float ly = sky.b() + 12; for (size_t i = 0; i < lines.size(); i++, ly += rh) { const Line& l = lines[i]; const float z = ui_calm || out ? 1 : out3((age - .22f - .09f * (float)i) / .26f); ui_push({b.x, ly}, 1, {(1 - z) * -26, 0}, z); sk_frame({b.x + 18, ly, 48, 48}, l.pic, 1); const float w = l.value.empty() ? 0 : ui_width(UF_BOLD, 19, l.value) + 12; ui_text(UF_BOLD, 17, b.x + 80, ly + 30, l.text, K_WHITE, LEFT, b.w - 102 - w); if (w > 0) ui_text(UF_BOLD, 19, b.r() - 22, ly + 31, l.value, l.value[0] == '-' ? ink(0xFF8A95) : K_YELLOW, RIGHT); ui_pop(); }
  const bool go = sk_button(uid("report ok"), {480 - 120, b.b() - 66, 240, 50}, "Start the day", SK_YES); ui_pop(); if (page_front() && (go || ui_in.hit & PB_BACK || (ui_in.up && !b.has(ui_in.at) && !ui_in.drag))) { if (!go) ui_sound(US_BACK); page_close(); } }

''')
open(f,'w').write(s); print(len(s))
