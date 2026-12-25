import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61'); from ed import F
r=F('render.cpp')
r.r("l2d_points(m, a.b[1], a.points); if (!a.filled) l2d_corners(m, a.b[2], a.corners);","while (l2d_points(m, a.b[1], a.points)) {} if (!a.filled) l2d_corners(m, a.b[2], a.corners);")
# ---- the copies for saves and photos: rows go straight to where they are needed
r.r("""static bool fetch(Copy& c, int n) { // true: now all of it is there
  if (c.row < 0 || g_frame < c.at + 4) return false; /* the chip may still be drawing it */ n = std::min(n, c.h - c.row); static std::vector<uint8_t> b; b.resize((size_t)c.w * n * 4); c.rgb.resize((size_t)c.w * c.h * 3);""",
"""static bool fetch(Copy& c, uint8_t* rgb, int n) { // true: now all of it is there
  if (c.row < 0 || g_frame < c.at + 4) return false; /* the chip may still be drawing it */ n = std::min(n, c.h - c.row); static std::vector<uint8_t> b; b.resize((size_t)c.w * n * 4);""")
r.r("uint8_t* o = &c.rgb[(size_t)(c.row + y) * c.w * 3];","uint8_t* o = &rgb[(size_t)(c.row + y) * c.w * 3];")
r.r("""void snap_fetch() { if (shot.fb && shot.row < 0) shot.row = 0; } bool snap_shot(std::vector<uint8_t>& rgb, int rows) { if (!fetch(shot, rows)) return false; rgb.swap(shot.rgb); return true; }
void snap_photo() { photoAsked = true; snap = 1; } bool snap_photo(std::vector<uint8_t>& rgb, int rows) { if (!fetch(photo, rows)) return false; rgb.swap(photo.rgb); photo.rgb = {}; glDeleteFramebuffers(1, &photo.fb); glDeleteTextures(1, &photo.tx); photo.fb = photo.tx = 0; forget_state(); return true; }""",
"""void snap_fetch() { shot.row = 0; } bool snap_shot(uint8_t* rgb, int rows) { return fetch(shot, rgb, rows); }
void snap_photo() { photoAsked = true; snap = 1; } void snap_photo_end() { photoAsked = false; if (!photo.fb) return; glDeleteFramebuffers(1, &photo.fb); glDeleteTextures(1, &photo.tx); photo = {}; forget_state(); } bool snap_photo_there() { return photo.fb; } bool snap_photo(uint8_t* rgb, int rows) { if (!fetch(photo, rgb, rows)) return false; snap_photo_end(); return true; }""")
r.r("namespace { struct Copy { GLuint tx = 0, fb = 0; int w = 0, h = 0, at = -1, row = -1; std::vector<uint8_t> rgb; }; }","namespace { struct Copy { GLuint tx = 0, fb = 0; int w = 0, h = 0, at = -1, row = -1; }; }")
i=r.t.index("static Copy shot, photo;"); print(r.t[i:i+1900])
r.w()
