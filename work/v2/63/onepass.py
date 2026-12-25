P='/home/user/ntraholic-vita-port/port/engine/'
s=open(P+'fast.h').read()
def cut(a,b):
    i=s.index(a); j=s.index(b,i); return i,j
# ---- turn and flip: from one place to another, with the rectangle around the result
i,j=cut("static inline void fast_turn(FP2* p, int n, const FAff& m) {","static inline void fast_mix(")
s=s[:i]+'''static inline void fast_turn(const FP2* s, FP2* p, int n, const FAff& m, float box[4]) { // flat points, from s to p (which may be the same); box: smallest and largest x and y
  int i = 0; box[0] = box[1] = 1e9f; box[2] = box[3] = -1e9f;
#ifdef __ARM_NEON
  const float32x2_t A = {m.a, m.d}, B = {m.b, m.e}, T = {m.tx, m.ty}; float32x4_t lo = vdupq_n_f32(1e9f), hi = vdupq_n_f32(-1e9f);
  for (; i + 4 <= n; i += 4) { float32x4_t a = vld1q_f32(&s[i].x), b = vld1q_f32(&s[i + 2].x); __builtin_prefetch(&s[i + 16]); __builtin_prefetch(&p[i + 16], 1); float32x2_t r0 = vmla_lane_f32(T, A, vget_low_f32(a), 0), r1 = vmla_lane_f32(T, A, vget_high_f32(a), 0), r2 = vmla_lane_f32(T, A, vget_low_f32(b), 0), r3 = vmla_lane_f32(T, A, vget_high_f32(b), 0);
    r0 = vmla_lane_f32(r0, B, vget_low_f32(a), 1); r1 = vmla_lane_f32(r1, B, vget_high_f32(a), 1); r2 = vmla_lane_f32(r2, B, vget_low_f32(b), 1); r3 = vmla_lane_f32(r3, B, vget_high_f32(b), 1); a = vcombine_f32(r0, r1); b = vcombine_f32(r2, r3); lo = vminq_f32(lo, vminq_f32(a, b)); hi = vmaxq_f32(hi, vmaxq_f32(a, b)); vst1q_f32(&p[i].x, a); vst1q_f32(&p[i + 2].x, b); }
  vst1_f32(box, vmin_f32(vget_low_f32(lo), vget_high_f32(lo))); vst1_f32(box + 2, vmax_f32(vget_low_f32(hi), vget_high_f32(hi)));
#endif
  for (; i < n; i++) { const float x = s[i].x, y = s[i].y, X = m.a * x + m.b * y + m.tx, Y = m.d * x + m.e * y + m.ty; p[i] = {X, Y}; box[0] = std::min(box[0], X); box[1] = std::min(box[1], Y); box[2] = std::max(box[2], X); box[3] = std::max(box[3], Y); } }

static inline void fast_flip(const FP2* s, FP2* p, int n, float box[4]) { // the other way up
  int i = 0; box[0] = box[1] = 1e9f; box[2] = box[3] = -1e9f;
#ifdef __ARM_NEON
  const uint32x4_t k = {0, 0x80000000u, 0, 0x80000000u}; float32x4_t lo = vdupq_n_f32(1e9f), hi = vdupq_n_f32(-1e9f);
  for (; i + 4 <= n; i += 4) { __builtin_prefetch(&s[i + 16]); __builtin_prefetch(&p[i + 16], 1); const uint32x4_t a = veorq_u32(vld1q_u32((const uint32_t*)&s[i].x), k), b = veorq_u32(vld1q_u32((const uint32_t*)&s[i + 2].x), k); vst1q_u32((uint32_t*)&p[i].x, a); vst1q_u32((uint32_t*)&p[i + 2].x, b); const float32x4_t c = vreinterpretq_f32_u32(a), d = vreinterpretq_f32_u32(b); lo = vminq_f32(lo, vminq_f32(c, d)); hi = vmaxq_f32(hi, vmaxq_f32(c, d)); }
  vst1_f32(box, vmin_f32(vget_low_f32(lo), vget_high_f32(lo))); vst1_f32(box + 2, vmax_f32(vget_low_f32(hi), vget_high_f32(hi)));
#endif
  for (; i < n; i++) { const float x = s[i].x, y = -s[i].y; p[i] = {x, y}; box[0] = std::min(box[0], x); box[1] = std::min(box[1], y); box[2] = std::max(box[2], x); box[3] = std::max(box[3], y); } }

'''+s[j:]
# ---- the grid
i=s.index("// points through a grid of cells; quad:")
s=s[:i]+'''// points through a grid of cells, from s to p (which may be the same); quad: the four corners of a cell are mixed evenly, otherwise a cell is two triangles. far(from, to) moves a point that lies outside; ring() gives the grid with one more row of points around it, for all of them that lie less than two grids away. box: smallest and largest x and y of the result
template <class F, class R> static inline void fast_grid(const FP2* g, int rows, int cols, bool quad, const FP2* s, FP2* p, int n, float box[4], F far, R ring) {
  const int st = cols + 1; const float fc = (float)cols, fr = (float)rows; int i = 0; box[0] = box[1] = 1e9f; box[2] = box[3] = -1e9f; (void)ring;
#ifdef __ARM_NEON
  const float32x4_t FC = vdupq_n_f32(fc), FR = vdupq_n_f32(fr), one = vdupq_n_f32(1), nil = vdupq_n_f32(0); const int32x4_t ST = vdupq_n_s32(st), RW = vdupq_n_s32(cols + 3), I1 = vdupq_n_s32(1), CX = vdupq_n_s32(cols - 1), CY = vdupq_n_s32(rows - 1), OX = vdupq_n_s32(cols + 1), OY = vdupq_n_s32(rows + 1); const FP2* e = nullptr; float32x4_t lo = vdupq_n_f32(1e9f), hi = vdupq_n_f32(-1e9f);
  for (; i + 4 <= n; i += 4) { const float32x4x2_t q = vld2q_f32(&s[i].x); __builtin_prefetch(&s[i + 12]); __builtin_prefetch(&p[i + 12], 1); const float32x4_t x = vmulq_f32(q.val[0], FC), y = vmulq_f32(q.val[1], FR); const uint32x4_t in = vandq_u32(vandq_u32(vcgeq_f32(x, nil), vcgeq_f32(y, nil)), vandq_u32(vcltq_f32(x, FC), vcltq_f32(y, FR)));
    const FP2* b = g; int w = st; int32x4_t at; float32x4_t wa, wb, wc, wd; const uint32x2_t all = vand_u32(vget_low_u32(in), vget_high_u32(in)); auto flat = [&](float32x4_t fx, float32x4_t fy) { const float32x4_t k = vsubq_f32(vaddq_f32(fx, fy), one); wa = vmaxq_f32(nil, vnegq_f32(k)); wd = vmaxq_f32(nil, k); wb = vminq_f32(fx, vsubq_f32(one, fy)); wc = vminq_f32(fy, vsubq_f32(one, fx)); };
    if ((vget_lane_u32(all, 0) & vget_lane_u32(all, 1)) == ~0u) { const int32x4_t ix = vcvtq_s32_f32(x), iy = vcvtq_s32_f32(y); const float32x4_t fx = vsubq_f32(x, vcvtq_f32_s32(ix)), fy = vsubq_f32(y, vcvtq_f32_s32(iy)); at = vmlaq_s32(ix, iy, ST); if (quad) { wd = vmulq_f32(fx, fy); wb = vsubq_f32(fx, wd); wc = vsubq_f32(fy, wd); wa = vsubq_f32(vsubq_f32(one, fx), wc); } else flat(fx, fy); }
    else { // some of them outside: the cells of the ring are two grids wide
      const float32x4_t two = vdupq_n_f32(2), half = vdupq_n_f32(.5f), three = vdupq_n_f32(3); const uint32x4_t near = vandq_u32(vandq_u32(vcgtq_f32(q.val[0], vnegq_f32(two)), vcgtq_f32(q.val[1], vnegq_f32(two))), vandq_u32(vcltq_f32(q.val[0], three), vcltq_f32(q.val[1], three))); const uint32x2_t ok = vand_u32(vget_low_u32(near), vget_high_u32(near)); if ((vget_lane_u32(ok, 0) & vget_lane_u32(ok, 1)) != ~0u) { for (int k = i; k < i + 4; k++) { far(s[k], p[k]); const float32x2_t r = vld1_f32(&p[k].x); lo = vminq_f32(lo, vcombine_f32(r, r)); hi = vmaxq_f32(hi, vcombine_f32(r, r)); } continue; }
      if (!e) e = ring(); b = e; w = cols + 3; auto cell = [&](float32x4_t u, float32x4_t x_, int32x4_t last, int32x4_t out, float32x4_t& f) { const uint32x4_t under = vcleq_f32(u, nil), over = vcgeq_f32(u, one); const int32x4_t c = vminq_s32(vcvtq_s32_f32(x_), last); f = vsubq_f32(x_, vcvtq_f32_s32(c)); f = vbslq_f32(under, vmulq_f32(vaddq_f32(u, two), half), f); f = vbslq_f32(over, vmulq_f32(vsubq_f32(u, one), half), f); return vbslq_s32(over, out, vbicq_s32(vaddq_s32(c, I1), vreinterpretq_s32_u32(under))); };
      float32x4_t fx, fy; const int32x4_t ix = cell(q.val[0], x, CX, OX, fx), iy = cell(q.val[1], y, CY, OY, fy); at = vmlaq_s32(ix, iy, RW); flat(fx, fy); if (quad) { const float32x4_t d = vmulq_f32(fx, fy), c = vsubq_f32(fy, d); wd = vbslq_f32(in, d, wd); wb = vbslq_f32(in, vsubq_f32(fx, d), wb); wc = vbslq_f32(in, c, wc); wa = vbslq_f32(in, vsubq_f32(vsubq_f32(one, fx), c), wa); } }
    const FP2 *g0 = b + vgetq_lane_s32(at, 0), *g1 = b + vgetq_lane_s32(at, 1), *g2 = b + vgetq_lane_s32(at, 2), *g3 = b + vgetq_lane_s32(at, 3);
    float32x4_t t0 = vld1q_f32(&g0->x), t1 = vld1q_f32(&g1->x), b0 = vld1q_f32(&g0[w].x), b1 = vld1q_f32(&g1[w].x); float32x2_t r0 = vmul_lane_f32(vget_low_f32(t0), vget_low_f32(wa), 0), r1 = vmul_lane_f32(vget_low_f32(t1), vget_low_f32(wa), 1); r0 = vmla_lane_f32(r0, vget_high_f32(t0), vget_low_f32(wb), 0); r1 = vmla_lane_f32(r1, vget_high_f32(t1), vget_low_f32(wb), 1);
    float32x4_t t2 = vld1q_f32(&g2->x), t3 = vld1q_f32(&g3->x), b2 = vld1q_f32(&g2[w].x), b3 = vld1q_f32(&g3[w].x); float32x2_t r2 = vmul_lane_f32(vget_low_f32(t2), vget_high_f32(wa), 0), r3 = vmul_lane_f32(vget_low_f32(t3), vget_high_f32(wa), 1); r2 = vmla_lane_f32(r2, vget_high_f32(t2), vget_high_f32(wb), 0); r3 = vmla_lane_f32(r3, vget_high_f32(t3), vget_high_f32(wb), 1);
    r0 = vmla_lane_f32(r0, vget_low_f32(b0), vget_low_f32(wc), 0); r1 = vmla_lane_f32(r1, vget_low_f32(b1), vget_low_f32(wc), 1); r2 = vmla_lane_f32(r2, vget_low_f32(b2), vget_high_f32(wc), 0); r3 = vmla_lane_f32(r3, vget_low_f32(b3), vget_high_f32(wc), 1);
    r0 = vmla_lane_f32(r0, vget_high_f32(b0), vget_low_f32(wd), 0); r1 = vmla_lane_f32(r1, vget_high_f32(b1), vget_low_f32(wd), 1); r2 = vmla_lane_f32(r2, vget_high_f32(b2), vget_high_f32(wd), 0); r3 = vmla_lane_f32(r3, vget_high_f32(b3), vget_high_f32(wd), 1); const float32x4_t o0 = vcombine_f32(r0, r1), o1 = vcombine_f32(r2, r3); lo = vminq_f32(lo, vminq_f32(o0, o1)); hi = vmaxq_f32(hi, vmaxq_f32(o0, o1)); vst1q_f32(&p[i].x, o0); vst1q_f32(&p[i + 2].x, o1); }
  vst1_f32(box, vmin_f32(vget_low_f32(lo), vget_high_f32(lo))); vst1_f32(box + 2, vmax_f32(vget_low_f32(hi), vget_high_f32(hi)));
#endif
  for (; i < n; i++) { const float x = s[i].x * fc, y = s[i].y * fr; if (!(x >= 0 && y >= 0 && x < fc && y < fr)) far(s[i], p[i]); else { const int cx = (int)x, cy = (int)y; const float fx = x - cx, fy = y - cy; float a, b, c, d; const FP2* q = g + cy * st + cx; if (quad) { d = fx * fy; b = fx - d; c = fy - d; a = 1 - fx - c; } else { float k = fx + fy - 1; a = std::max(0.f, -k); d = std::max(0.f, k); b = std::min(fx, 1 - fy); c = std::min(fy, 1 - fx); } p[i] = {q[0].x * a + q[1].x * b + q[st].x * c + q[st + 1].x * d, q[0].y * a + q[1].y * b + q[st].y * c + q[st + 1].y * d}; }
    box[0] = std::min(box[0], p[i].x); box[1] = std::min(box[1], p[i].y); box[2] = std::max(box[2], p[i].x); box[3] = std::max(box[3], p[i].y); } }
'''
open(P+'fast.h','w').write(s)

s=open(P+'moc3.h').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:160]); s=s.replace(a,b)
sub("late: hidden, its points are from an earlier picture */","late: hidden, its points are from an earlier picture */ float (*box)[4]; /* the smallest rectangle around each part */")
sub("MV2* grid; int32_t* gbase;","MV2 *grid, *ring; int32_t *gbase, *rbase; uint8_t* ringed; /* ring: the grids with one more row of points around them, made when a point lies outside (ringed) */")
open(P+'moc3.h','w').write(s)

s=open(P+'moc3.cpp').read()
sub("static int gridPts(const Moc& m) {","static int ringPts(const Moc& m) { int n = 0; for (int i = 0; i < m.c[MC_WARP]; i++) n += (m.s<int32_t>(S_WARP_ROWS)[i] + 3) * (m.s<int32_t>(S_WARP_COLS)[i] + 3); return n; }\nstatic int gridPts(const Moc& m) {")
sub("a(r.late, M);\n","a(r.late, M); a(r.box, M);\n")
sub("a(r.gbase, D + 1);","a(r.gbase, D + 1); a(r.ring, ringPts(m) + 4); a(r.rbase, D + 1); a(r.ringed, D + 1);")
sub("int g = 0; for (int i = 0; i < c[MC_DEF]; i++) if (m.s<int32_t>(S_DEF_TYPE)[i] == 0) { r->gbase[i] = g; g += m.s<int32_t>(S_WARP_VN)[m.s<int32_t>(S_DEF_SPEC)[i]]; }","int g = 0, h = 0; for (int i = 0; i < c[MC_DEF]; i++) if (m.s<int32_t>(S_DEF_TYPE)[i] == 0) { const int w = m.s<int32_t>(S_DEF_SPEC)[i]; r->gbase[i] = g; g += m.s<int32_t>(S_WARP_VN)[w]; r->rbase[i] = h; h += (m.s<int32_t>(S_WARP_ROWS)[w] + 3) * (m.s<int32_t>(S_WARP_COLS)[w] + 3); }")
i=s.index("// ---- warp: a grid of control points;"); j=s.index("// ---- drawing order: groups are sorted")
s=s[:i]+'''// ---- warp: a grid of control points; points outside the unit square follow an extension of the grid. The file's vertical axis points down: the outermost deformers turn it over, and with them everything inside
static inline MV2 tri(const MV2& a, const MV2& b, const MV2& c, const MV2& d, float u, float v) { if (u + v <= 1) return {a.x + (b.x - a.x) * u + (c.x - a.x) * v, a.y + (b.y - a.y) * u + (c.y - a.y) * v}; u = 1 - u; v = 1 - v; return {d.x + (c.x - d.x) * u + (b.x - d.x) * v, d.y + (c.y - d.y) * u + (b.y - d.y) * v}; }
struct Plane { MV2 o, du, dv; Plane(const MV2* g, int rows, int cols) { const int st = cols + 1; const MV2 a = g[0], b = g[cols], c = g[rows * st], d = g[rows * st + cols], e{d.x - a.x, d.y - a.y}, f{b.x - c.x, b.y - c.y}; du = {(e.x + f.x) * .5f, (e.y + f.y) * .5f}; dv = {(e.x - f.x) * .5f, (e.y - f.y) * .5f}; o = {(a.x + b.x + c.x + d.x) * .25f - (du.x + dv.x) * .5f, (a.y + b.y + c.y + d.y) * .25f - (du.y + dv.y) * .5f}; } MV2 at(float s, float t) const { return {o.x + du.x * s + dv.x * t, o.y + du.y * s + dv.y * t}; } }; // the averaged plane of a grid
static const MV2* ring_of(const Moc3Model& r, int d, const MV2* g, int rows, int cols) { // the area around a grid is one more ring of cells, whose outer corners lie on the averaged plane
  MV2* e = r.ring + r.rbase[d]; if (r.ringed[d]) return e; r.ringed[d] = 1; const Plane far(g, rows, cols); const int w = cols + 3, h = rows + 3; const float fc = (float)cols, fr = (float)rows;
  for (int j = 0; j < h; j++) { const float v = j == 0 ? -2.f : j == h - 1 ? 3.f : (float)(j - 1) / fr; MV2* o = e + j * w; o[0] = far.at(-2, v); o[w - 1] = far.at(3, v); if (j > 0 && j < h - 1) memcpy(o + 1, g + (j - 1) * (cols + 1), sizeof(MV2) * (size_t)(cols + 1)); else for (int i = 1; i < w - 1; i++) o[i] = far.at((float)(i - 1) / fc, v); } return e; }
static void warp_points(const Moc3Model& r, int d, const MV2* g, int rows, int cols, bool quad, const MV2* s, MV2* p, int n, float* box) {
  const int st = cols + 1; const float fc = (float)cols, fr = (float)rows;
  fast_grid((const FP2*)g, rows, cols, quad, (const FP2*)s, (FP2*)p, n, box, [&](const FP2& from, FP2& to) { MV2& pi = (MV2&)to; const float u = from.x, v = from.y, x = u * fc, y = v * fr;
    if (x >= 0 && y >= 0 && x < fc && y < fr) { int cx = (int)x, cy = (int)y; float fx = x - cx, fy = y - cy; const MV2* q = g + cy * st + cx; if (quad) { float a = (1 - fx) * (1 - fy), b = fx * (1 - fy), c = (1 - fx) * fy, d = fx * fy; pi = {q[0].x * a + q[1].x * b + q[st].x * c + q[st + 1].x * d, q[0].y * a + q[1].y * b + q[st].y * c + q[st + 1].y * d}; } else pi = tri(q[0], q[1], q[st], q[st + 1], fx, fy); return; }
    if (!(u > -2 && u < 3 && v > -2 && v < 3)) { pi = Plane(g, rows, cols).at(u, v); return; } const MV2* e = ring_of(r, d, g, rows, cols); const int w = cols + 3; auto cell = [](float u, float x, int n, float& s) { if (u <= 0) { s = (u + 2) * .5f; return 0; } if (u >= 1) { s = (u - 1) * .5f; return n + 1; } const int c = std::min((int)x, n - 1); s = x - c; return c + 1; }; float fx, fy; const int i = cell(u, x, cols, fx), j = cell(v, y, rows, fy); const MV2* q = e + j * w + i; pi = tri(q[0], q[1], q[w], q[w + 1], fx, fy); }, [&] { return (const FP2*)ring_of(r, d, g, rows, cols); }); }
static void rot_points(const Moc3Model& r, int d, const MV2* s_, MV2* p, int n, float* box) { float a = r.dAng[d] * 0.017453292519943295f, s = sinf(a) * r.dScale[d], c = cosf(a) * r.dScale[d], xx = c * r.dRx[d], xy = -s * r.dRy[d], yx = s * r.dRx[d], yy = c * r.dRy[d], ox = r.dOx[d], oy = r.dOy[d]; fast_turn((const FP2*)s_, (FP2*)p, n, {xx, xy, 0, ox, -yx, -yy, 0, oy}, box); }
static void through(const Moc3Model& r, int d, const MV2* s, MV2* p, int n, float* box) { const Moc& m = r.moc; if (m.s<int32_t>(S_DEF_TYPE)[d]) { rot_points(r, d, s, p, n, box); return; } int w = m.s<int32_t>(S_DEF_SPEC)[d]; warp_points(r, d, r.grid + r.gbase[d], m.s<int32_t>(S_WARP_ROWS)[w], m.s<int32_t>(S_WARP_COLS)[w], m.b[4] >= 2 && m.s<int32_t>(S_WARP_QUAD)[w], s, p, n, box); }

'''+s[j:]
i=s.index("static void mesh_points("); j=s.index("float g_mocEps = 1e-4f;")
s=s[:i]+'''static void mesh_points(Moc3Model& r, int i, const Mix& x) { // most parts have a single shape: it goes through its deformer straight from the file
  const Moc& m = r.moc; const int p = m.s<int32_t>(S_MESH_PARENT)[i], n = m.s<int32_t>(S_MESH_VN)[i]; const int32_t* at = m.s<int32_t>(S_KMESH_POS) + m.s<int32_t>(S_MESH_KF)[i]; const float* all = m.s<float>(S_POS); MV2* o = r.posPtr[i]; const MV2* s = o; if (x.n == 1) s = (const MV2*)(all + at[x.k[0]]); else mixv(x, at, all, (float*)o, n * 2); if (p >= 0) through(r, p, s, o, n, r.box[i]); else fast_flip((const FP2*)s, (FP2*)o, n, r.box[i]); r.dyn[i] |= 32; r.late[i] = 0; }
void moc3_rest(Moc3Model* r) { for (int i = 0; i < r->moc.c[MC_MESH]; i++) if (r->late[i]) { Mix x; mix(*r, r->moc.s<int32_t>(S_MESH_KB)[i], x); mesh_points(*r, i, x); } }

'''+s[j:]
sub("mixv(x, m.s<int32_t>(S_KWARP_POS) + f, m.s<float>(S_POS), (float*)g, n * 2);","mixv(x, m.s<int32_t>(S_KWARP_POS) + f, m.s<float>(S_POS), (float*)g, n * 2); float box[4]; r.ringed[d] = 0;")
sub("if (p >= 0) through(r, p, g, n); }","if (p >= 0) through(r, p, g, g, n, box); else fast_flip((const FP2*)g, (FP2*)g, n, box); }")
sub("if (p >= 0) { float len = m.s<int32_t>(S_DEF_TYPE)[p] ? 10.f : .1f; MV2 q = o; through(r, p, &q, 1); float dx = 0, dy = 0, e = 1; for (int k = 0; k < 10; k++, e *= .1f) { MV2 z{o.x, o.y - len * e}; through(r, p, &z, 1); dx = z.x - q.x; dy = z.y - q.y; if (dx != 0 || dy != 0) break; z = {o.x, o.y + len * e}; through(r, p, &z, 1); dx = q.x - z.x; dy = q.y - z.y; if (dx != 0 || dy != 0) break; }","if (p < 0) o.y = -o.y; else { float len = m.s<int32_t>(S_DEF_TYPE)[p] ? 10.f : .1f, box[4]; MV2 q; through(r, p, &o, &q, 1, box); float dx = 0, dy = 0, e = 1; for (int k = 0; k < 10; k++, e *= .1f) { MV2 z{o.x, o.y - len * e}; through(r, p, &z, &z, 1, box); dx = z.x - q.x; dy = q.y - z.y; if (dx != 0 || dy != 0) break; z = {o.x, o.y + len * e}; through(r, p, &z, &z, 1, box); dx = q.x - z.x; dy = z.y - q.y; if (dx != 0 || dy != 0) break; }")
sub("B.x -= dx * w[i + 1] * k; B.y -= dy * w[i + 1] * k; } }","B.x -= dx * w[i + 1] * k; B.y -= dy * w[i + 1] * k; } for (int q : {a, b}) fast_box((const FP2*)r.posPtr[q], m.s<int32_t>(S_MESH_VN)[q], r.box[q]); }")
i=s.index("  for (int i = 0; i < M; i++) if (re[i] == 2) fast_flip("); j=s.index("\n",i)+1
s=s[:i]+s[j:]
sub("mesh_points(r, i, x); re[i] = 2; } else r.late[i] = 1; }","mesh_points(r, i, x); } else r.late[i] = 1; }")
open(P+'moc3.cpp','w').write(s)

s=open(P+'render.cpp').read()
sub("else fast_box((const FP2*)m.posPtr[i], vn[i], box); float x0 = box[0], y0 = box[1], x1 = box[2], y1 = box[3];","else memcpy(box, m.box[i], sizeof box); float x0 = box[0], y0 = box[1], x1 = box[2], y1 = box[3];")
sub("cut_box(m, c, box); } else fast_box((const FP2*)m.posPtr[d], vn[d], box);","cut_box(m, c, box); } else memcpy(box, m.box[d], sizeof box);")
# upload: only what was worked out
sub("if (send_) { glBufferData(GL_ARRAY_BUFFER, nv * 8, m.pos, GL_STREAM_DRAW); v->sent = (int)m.rev; }","if (send_) { send_points(v, nv); v->sent = (int)m.rev; }")
sub("static void l2d_arrays(L2DView* v) {\n",'''static void send_points(const L2DView* v, int nv) { // hidden parts and squares that aren't needed are left out; gaps of up to 32 points are sent along
  const Moc3Model& m = *v->m; const int32_t* vn = m.moc.s<int32_t>(43); glBufferData(GL_ARRAY_BUFFER, nv * 8, nullptr, GL_STREAM_DRAW); int from = 0, to = 0; auto send = [&] { if (to > from) glBufferSubData(GL_ARRAY_BUFFER, from * 8, (to - from) * 8, m.pos + from); }; auto add = [&](int at, int n) { if (at > to + 32) { send(); from = at; } to = at + n; };
  for (int i = 0; i < m.moc.c[MC_MESH]; i++) if (!m.late[i]) add(m.vbase[i], vn[i]); for (size_t i = 0; i < v->need.size(); i++) if (v->need[i]) add(v->cuts->list[i].v0, (int)v->cuts->list[i].at.size()); send(); }
static void l2d_arrays(L2DView* v) {
''')
open(P+'render.cpp','w').write(s)
