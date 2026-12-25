import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61'); from ed import F
r=F('render.cpp')
r.r("if (c.row < 0 || g_frame < c.at + 4) return false; /* the chip may still be drawing it */","if (c.row < 0 || !c.fb || g_frame < c.at + 4) return false; /* the chip may still be drawing it */")
r.r("void snap_fetch() { shot.row = 0; } bool snap_shot(","void snap_fetch(bool on) { if (on) shot.row = 0; else shot.row = -1; } bool snap_shot(")
r.r("void snap_photo() { photoAsked = true; snap = 1; }","void snap_photo() { photo.row = -1; photoAsked = true; snap = 1; }")
r.w()
h=F('app.h')
h.r("void snap_fetch(); bool snap_shot(std::vector<uint8_t>& rgb, int rows); void snap_photo(); bool snap_photo(std::vector<uint8_t>& rgb, int rows); // copies of it, rows from the top: the small one for the saves",
    "void snap_fetch(bool on); bool snap_shot(uint8_t* rgb, int rows); void snap_photo(); bool snap_photo_there(); bool snap_photo(uint8_t* rgb, int rows); void snap_photo_end(); // copies of it, some rows at a time (true: that was the last one), from the top: one of SHOT_W x SHOT_H for the saves")
h.w()
p=F('photo.cpp')
p.r("static bool asked; static std::vector<uint8_t> shot;","static bool asked; static std::unique_ptr<uint8_t[]> shot;")
p.r("static void leave() { if (Camera* c","static void leave() { if (asked) { snap_photo_end(); snap_drop(); } if (Camera* c")
p.r("static bool png_of(const std::vector<uint8_t>& rgb,","static bool png_of(const uint8_t* rgb,")
p.r("raw.insert(raw.end(), rgb.begin() + (long)((size_t)y * w * 3), rgb.begin() + (long)((size_t)(y + 1) * w * 3));","raw.insert(raw.end(), rgb + (size_t)y * w * 3, rgb + (size_t)(y + 1) * w * 3);")
p.r("state = png_of(shot, 960, 540, f)","state = png_of(shot.get(), 960, 540, f)")
p.r("if (asked && snap_ready()) { asked = false; state = 1; snap_drop(); } else if (state == 1 && !handed && snap_photo(shot, 16)) {",
    "if (asked && snap_ready()) { asked = false; state = snap_photo_there() ? 1 : 3; snap_drop(); if (!shot) shot.reset(new uint8_t[960 * 540 * 3]); /* not cleared: that alone would take half a picture's time */ } else if (state == 1 && !handed && snap_photo(shot.get(), 16)) {")
p.w()
t=F('tex.cpp')
t.r("// the GL name of a picture; 0 when there is nothing to show\nuint32_t tex_gl(Texture* t) {",
"""void tex_rows(Texture* t, const uint8_t* rgb, int y, int n) { // an opaque picture made at run time that comes a few rows at a time (y: the first of them, from the top). They go straight to their place, so nothing may show it meanwhile
  n = std::min(n, t->ph - y); const int w = t->pw; if (n <= 0) return; if (!t->gl) { GLuint g; glGenTextures(1, &g); glBindTexture(GL_TEXTURE_2D, g); params(t->filter, t->wrapU, t->wrapV); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, t->ph, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); t->gl = g; t->bytes = (uint32_t)(w * t->ph * 4); texTotal += t->bytes; live.push_back(t);
#ifdef __vita__
    t->direct = (uint8_t*)vglGetTexDataPointer(GL_TEXTURE_2D);
#endif
  } t->rev = ++revs; static std::vector<uint32_t> b; uint32_t* to; const size_t row = (size_t)(w + 7) & ~(size_t)7;
#ifdef __vita__
  to = (uint32_t*)t->direct;
#else
  b.assign(row * (size_t)n, 0); to = b.data() - row * (size_t)(t->ph - y - n);
#endif
  rgb += (size_t)y * w * 3; for (int i = 0; i < n; i++) { uint32_t* o = to + row * (size_t)(t->ph - 1 - y - i); for (int x = 0; x < w; x++, rgb += 3) o[x] = rgb[0] | (uint32_t)rgb[1] << 8 | (uint32_t)rgb[2] << 16 | 0xff000000u; }
#ifndef __vita__
  glBindTexture(GL_TEXTURE_2D, t->gl); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glPixelStorei(GL_UNPACK_ROW_LENGTH, (GLint)row); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, t->ph - y - n, w, n, GL_RGBA, GL_UNSIGNED_BYTE, b.data()); glPixelStorei(GL_UNPACK_ROW_LENGTH, 0);
#endif
}
// the GL name of a picture; 0 when there is nothing to show
uint32_t tex_gl(Texture* t) {""")
t.w()
g=F('gfx.h'); i=g.t.index("uint32_t tex_gl("); print(g.t[i-120:i+200]); g.r("uint32_t tex_gl(","void tex_rows(Texture* t, const uint8_t* rgb, int y, int n); uint32_t tex_gl("); g.w()
a=F('app.cpp')
a.r("static Texture* rgb_tex(Texture*& t, const uint8_t* rgb, int w, int h) { if (!t) { t = new Texture; t->name = \"Save picture\"; t->w = t->pw = w; t->h = t->ph = h; t->dyn = true; adopt(t, C_Texture2D, &TI_UnityEngine_Texture2D); } t->pix.resize(",
    "static Texture* pic_new(int w, int h) { Texture* t = new Texture; t->name = \"Save picture\"; t->w = t->pw = w; t->h = t->ph = h; t->dyn = true; adopt(t, C_Texture2D, &TI_UnityEngine_Texture2D); return t; } static Texture* rgb_tex(Texture*& t, const uint8_t* rgb, int w, int h) { if (!t) t = pic_new(w, h); t->pix.resize(")
a.r("""Texture* slot_shot(int n) { // comes from the card in the background; until then the small picture stands in for it
  if (n < 0 || n >= SLOTS || !smallOk[n]) return nullptr; if (shotOf == n) return shotTex; static std::shared_ptr<DiskPart> way; static int of = -1; static int64_t when; if (of != n || when != g_slots[n].when || !way) { of = n; when = g_slots[n].when; way = disk_ask(""",
"""Texture* slot_shot(int n) { // comes from the card in the background and goes to the graphics chip a few rows at a time; until then the small picture stands in for it
  static int seen = -9, row; if (n < 0 || n >= SLOTS || !smallOk[n]) return nullptr; if (shotOf == n) { seen = g_frame; return shotTex; } static std::shared_ptr<DiskPart> way; static int of = -1; static int64_t when; if (of != n || when != g_slots[n].when || !way) { of = n; when = g_slots[n].when; row = 0; way = disk_ask(""")
a.r("if (disk_state(*way) != 1) return smallTex[n]; rgb_tex(shotTex, (const uint8_t*)way->data.data(), SHOT_W, SHOT_H); shotOf = n; way = nullptr; return shotTex; }",
    "if (disk_state(*way) != 1 || g_frame < seen + 4) return smallTex[n]; /* the chip may still be drawing with it */ if (!shotTex) shotTex = pic_new(SHOT_W, SHOT_H); shotOf = -1; tex_rows(shotTex, (const uint8_t*)way->data.data(), row, 36); if ((row += 36) < SHOT_H) return smallTex[n]; shotOf = n; way = nullptr; seen = g_frame; return shotTex; }")
i=a.t.index("static void shots() {"); j=a.t.index("static void slot_write("); a.t=a.t[:i]+"""static void shots() { // it comes a few rows at a time and straight to its place in the file, so that saving never holds up the game
  static std::string f; static int row = -1; const size_t small = sizeof(SlotH), large = small + SMALL_W * SMALL_H * 3; if (due.empty()) { snap_fetch(false); row = -1; return; } if (f.empty()) { f.resize(large + SHOT_W * SHOT_H * 3); return; }
  uint8_t *a = (uint8_t*)&f[small], *b = (uint8_t*)&f[large]; if (row < 0) { if (snap_shot(b, page_any() ? 24 : 8)) row = 0; return; }
  if (row < SMALL_H) { for (int e = std::min<int>(SMALL_H, row + 13); row < e; row++) { const int y0 = row * SHOT_H / SMALL_H, y1 = (row + 1) * SHOT_H / SMALL_H; int k[SMALL_W * 3] = {}; for (int y = y0; y < y1; y++) { const uint8_t* q = b + (size_t)y * SHOT_W * 3; for (int x = 0; x < SMALL_W; x++) for (const uint8_t* e2 = b + ((size_t)y * SHOT_W + (size_t)((x + 1) * SHOT_W / SMALL_W)) * 3; q < e2; q += 3) for (int c = 0; c < 3; c++) k[x * 3 + c] += q[c]; } for (int x = 0; x < SMALL_W; x++) { const int m = ((x + 1) * SHOT_W / SMALL_W - x * SHOT_W / SMALL_W) * (y1 - y0); for (int c = 0; c < 3; c++) a[((size_t)row * SMALL_W + x) * 3 + c] = (uint8_t)((k[x * 3 + c] + m / 2) / m); } } return; }
  const Due d = due.back(); due.pop_back(); if (g_slots[d.slot].used && g_slots[d.slot].when == d.h.when) { rgb_tex(smallTex[d.slot], a, SMALL_W, SMALL_H); smallOk[d.slot] = true; } memcpy(&f[0], &d.h, sizeof d.h); disk_keep(side_file(d.slot), ""); if (due.empty()) { disk_write(side_file(d.slot), std::move(f)); f = {}; } else disk_write(side_file(d.slot), f); }
"""+a.t[j:]
a.r("no_shot(n); due.push_back({n, h}); snap_fetch(); }","no_shot(n); due.push_back({n, h}); snap_fetch(true); }")
a.w()
