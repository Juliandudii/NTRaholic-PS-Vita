B='/home/user/ntraholic-vita-port/port/engine/'
def patch(n,reps):
    s=open(B+n,encoding='utf-8').read()
    for a,b in reps:
        assert s.count(a)==1,(n,s.count(a),a[:100]); s=s.replace(a,b)
    open(B+n,'w',encoding='utf-8').write(s)
r=open(B+'render.cpp',encoding='utf-8').read(); a=r.index("bool snap_small(std::vector<uint8_t>& rgb, int w, int h) {"); b=r.index("  return true; }\n",a)+len("  return true; }\n")
r=r[:a]+"""// ---- the kept picture for the saves and the photos. Fetching a whole screen from the graphics memory takes the console 80 ms, so nothing waits for that: the graphics chip makes a copy in the right size, and each of the next pictures fetches a few rows of it
static bool fetch(Copy& c, int n) { // true: now all of it is there
  if (c.row < 0 || g_frame < c.at + 4) return false; /* the chip may still be drawing it */ n = std::min(n, c.h - c.row); static std::vector<uint8_t> b; b.resize((size_t)c.w * n * 4); c.rgb.resize((size_t)c.w * c.h * 3); glBindFramebuffer(GL_READ_FRAMEBUFFER, c.fb); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, c.h - c.row - n, c.w, n, GL_RGBA, GL_UNSIGNED_BYTE, b.data()); glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
  for (int y = 0; y < n; y++) { const uint8_t* q = &b[(size_t)(n - 1 - y) * c.w * 4]; uint8_t* o = &c.rgb[(size_t)(c.row + y) * c.w * 3]; for (int x = 0; x < c.w; x++, q += 4, o += 3) { o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; } } c.row += n; if (c.row < c.h) return false; c.row = -1; return true; }
void snap_fetch() { if (shot.fb && shot.row < 0) shot.row = 0; } bool snap_shot(std::vector<uint8_t>& rgb, int rows) { if (!fetch(shot, rows)) return false; rgb.swap(shot.rgb); return true; }
void snap_photo() { photoAsked = true; snap = 1; } bool snap_photo(std::vector<uint8_t>& rgb, int rows) { if (!fetch(photo, rows)) return false; rgb.swap(photo.rgb); photo.rgb = {}; glDeleteFramebuffers(1, &photo.fb); glDeleteTextures(1, &photo.tx); photo.fb = photo.tx = 0; forget_state(); return true; }
"""+r[b:]
open(B+'render.cpp','w',encoding='utf-8').write(r)
patch('render.cpp',[
("static void run(Pass& p) {\n","""namespace { struct Copy { GLuint tx = 0, fb = 0; int w = 0, h = 0, at = -1, row = -1; std::vector<uint8_t> rgb; }; } static Copy shot, photo; static bool photoAsked; // copies of the kept picture that are fetched afterwards; at: the picture they were drawn in, row: the next one to fetch, -1: nobody asks for it
static void copy_of(Copy& c, int w, int h) { c.w = w; c.h = h; c.tx = new_tex(w, h); c.fb = new_fb(c.tx, 0); forget_state(); }
static void copies(const St& copy) { // from txMain[0]
  auto full = [&](GLuint from) { state(copy); on.t0 = ~0u; bind_tex(0, from); arrays(0); glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_SHORT, nullptr); };
  if (shot.row < 0) { if (!shot.fb) copy_of(shot, SHOT_W, SHOT_H); target((int)fbMain[1], 0, 0, SHOT_W * 2, SHOT_H * 2); full(txMain[0]); target((int)shot.fb, 0, 0, SHOT_W, SHOT_H); glViewport(0, 0, vpW / 2, vpH / 2); full(txMain[1]); shot.at = g_frame; } // first to twice the size, then half of that: every point of the picture counts. The other picture is free at this moment
  if (photoAsked && photo.row < 0) { photoAsked = false; if (!photo.fb) copy_of(photo, vpW, vpH); target((int)photo.fb, 0, 0, vpW, vpH); full(txMain[0]); photo.at = g_frame; photo.row = 0; } }
static void run(Pass& p) {
"""),
("if (kept && p.keep && pic == txStand) over(fbMain[0], 0, 0); over(0, vpX, vpY); } }","if (kept && p.keep && pic == txStand) over(fbMain[0], 0, 0); if (p.keep) copies(copy); over(0, vpX, vpY); } }"),
])
patch('app.h',[
("void snap_drop(); bool snap_small(std::vector<uint8_t>& rgb, int w, int h); void render_still(); // render.cpp: keeps the game's last picture; small copy of it, rows from the top; the kept picture with the pages on top",
 "void snap_drop(); void render_still(); // render.cpp: keeps the game's last picture; the kept picture with the pages on top\nenum { SHOT_W = 384, SHOT_H = 216 }; void snap_fetch(); bool snap_shot(std::vector<uint8_t>& rgb, int rows); void snap_photo(); bool snap_photo(std::vector<uint8_t>& rgb, int rows); // copies of it, rows from the top: the small one for the saves, the whole one for a photo. They come a few rows per picture; true: here it is"),
])
patch('app.cpp',[
("enum { SMALL_W = 92, SMALL_H = 52, SHOT_W = 384, SHOT_H = 216 };","enum { SMALL_W = 92, SMALL_H = 52 };"),
("  SlotH h; memcpy(h.magic, \"NTSP\", 4); h.version = 1; h.day = g->f_days; h.money = g->f_money; h.when = stamp; h.played = playedHere; std::vector<uint8_t> a, b; if (snap_small(a, SMALL_W, SMALL_H) && snap_small(b, SHOT_W, SHOT_H)) { std::string t((const char*)&h, sizeof h); t.append((const char*)a.data(), a.size()); t.append((const char*)b.data(), b.size()); disk_keep(side_file(n), side); disk_write(side_file(n), std::move(t)); } else if (side.empty()) disk_remove(side_file(n)); else disk_move(side_file(n), side); slot_read(n, undo); }",
 "  SlotH h; memcpy(h.magic, \"NTSP\", 4); h.version = 1; h.day = g->f_days; h.money = g->f_money; h.when = stamp; h.played = playedHere; if (side.empty()) disk_remove(side_file(n)); else disk_move(side_file(n), side); slot_read(n, undo); no_shot(n); due.push_back({n, h}); snap_fetch(); }"),
("static void slot_write(int n, const std::string& game, const std::string& side, bool undo) {","""namespace { struct Due { int slot; SlotH h; }; } static std::vector<Due> due; static void no_shot(int n) { for (size_t i = due.size(); i-- > 0;) if (due[i].slot == n) due.erase(due.begin() + (long)i); } // saves whose picture is still on its way
static void shots() { // it comes a few rows at a time, so that saving never holds up the game
  static std::vector<uint8_t> b, a; static int row = -1; if (due.empty()) { row = -1; return; } if (row < 0) { if (!snap_shot(b, page_any() ? 24 : 8)) return; row = 0; a.resize(SMALL_W * SMALL_H * 3); return; }
  if (row < SMALL_H) { for (int e = std::min<int>(SMALL_H, row + 13); row < e; row++) { const int y0 = row * SHOT_H / SMALL_H, y1 = (row + 1) * SHOT_H / SMALL_H; int k[SMALL_W * 3] = {}; for (int y = y0; y < y1; y++) { const uint8_t* q = &b[(size_t)y * SHOT_W * 3]; for (int x = 0; x < SMALL_W; x++) for (const uint8_t* e2 = &b[((size_t)y * SHOT_W + (size_t)((x + 1) * SHOT_W / SMALL_W)) * 3]; q < e2; q += 3) for (int c = 0; c < 3; c++) k[x * 3 + c] += q[c]; } for (int x = 0; x < SMALL_W; x++) { const int m = ((x + 1) * SHOT_W / SMALL_W - x * SHOT_W / SMALL_W) * (y1 - y0); for (int c = 0; c < 3; c++) a[((size_t)row * SMALL_W + x) * 3 + c] = (uint8_t)((k[x * 3 + c] + m / 2) / m); } } return; }
  row = -1; for (Due& d : due) { std::string t; t.reserve(sizeof d.h + a.size() + b.size()); t.append((const char*)&d.h, sizeof d.h); t.append((const char*)a.data(), a.size()); t.append((const char*)b.data(), b.size()); disk_keep(side_file(d.slot), ""); disk_write(side_file(d.slot), std::move(t)); if (g_slots[d.slot].used && g_slots[d.slot].when == d.h.when) { rgb_tex(smallTex[d.slot], a.data(), SMALL_W, SMALL_H); smallOk[d.slot] = true; } } due.clear(); }
static void slot_write(int n, const std::string& game, const std::string& side, bool undo) {"""),
("if (!disk_there(a + \".before\")) return; disk_move(a, a + \".x\");","if (!disk_there(a + \".before\")) return; no_shot(n); disk_move(a, a + \".x\");"),
("void slot_delete(int n) { disk_move(","void slot_delete(int n) { no_shot(n); disk_move("),
("not_written(); autosave(); battery();","not_written(); shots(); autosave(); battery();"),
])
patch('photo.cpp',[
("asked = true; snap_wanted(); flash = 1;","asked = true; snap_photo(); flash = 1;"),
("if (!asked || !snap_ready()) return; asked = false; if (snap_small(shot, 960, 540)) { if (!work) { work = new Sem; sys_thread(writer, T_LOADER); } state = 1; tally(TA_SNAPS); work->post(); } snap_drop(); }",
 "if (asked && snap_ready()) { asked = false; state = 1; snap_drop(); } else if (state == 1 && !handed && snap_photo(shot, 16)) { if (!work) { work = new Sem; sys_thread(writer, T_LOADER); } handed = true; tally(TA_SNAPS); work->post(); } }"),
("static volatile int state; // state: 1 being written, 2 written, 3 failed","static volatile int state; static bool handed; // state: 1 being fetched and written, 2 written, 3 failed; handed: the writer has it"),
("if (int s = state; s > 1) { state = 0;","if (int s = state; s > 1) { state = 0; handed = false;"),
])
