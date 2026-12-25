// The loops over many points. The console's vector unit takes up to four points at a time; every loop also exists in plain C++, for the test programs and for the points that are left over.
#pragma once
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <algorithm>
#ifdef __ARM_NEON
#include <arm_neon.h>
#endif
struct FP2 { float x, y; }; struct FVtx { float x, y, u, v; uint32_t c; }; struct FUiv { float x, y, z, u, v; uint32_t c; }; // the same layouts as V2/MV2, Vtx/UiV and UIV
struct FAff { float a, b, c, tx, d, e, f, ty; }; // x' = a x + b y + c z + tx, y' = d x + e y + f z + ty

static inline void fast_index(uint16_t* d, const uint16_t* s, size_t n, uint32_t add) { // numbers of points, moved on
  size_t i = 0;
#ifdef __ARM_NEON
  uint16x8_t a = vdupq_n_u16((uint16_t)add); for (; i + 16 <= n; i += 16) { uint16x8_t p = vld1q_u16(s + i), q = vld1q_u16(s + i + 8); vst1q_u16(d + i, vaddq_u16(p, a)); vst1q_u16(d + i + 8, vaddq_u16(q, a)); }
#endif
  for (; i < n; i++) d[i] = (uint16_t)(s[i] + add); }

static inline void fast_points(const FAff& m, const FP2* pos, const FP2* uv, size_t n, uint32_t col, FVtx* o) { // flat points with one colour
  size_t i = 0;
#ifdef __ARM_NEON
  const float32x2_t A = {m.a, m.d}, B = {m.b, m.e}, T = {m.tx, m.ty};
  for (; i + 4 <= n; i += 4) { float32x4_t p = vld1q_f32(&pos[i].x), q = vld1q_f32(&pos[i + 2].x), u = vld1q_f32(&uv[i].x), w = vld1q_f32(&uv[i + 2].x); __builtin_prefetch(&pos[i + 16]); __builtin_prefetch(&uv[i + 16]);
    float32x2_t r0 = vmla_lane_f32(T, A, vget_low_f32(p), 0), r1 = vmla_lane_f32(T, A, vget_high_f32(p), 0), r2 = vmla_lane_f32(T, A, vget_low_f32(q), 0), r3 = vmla_lane_f32(T, A, vget_high_f32(q), 0);
    r0 = vmla_lane_f32(r0, B, vget_low_f32(p), 1); r1 = vmla_lane_f32(r1, B, vget_high_f32(p), 1); r2 = vmla_lane_f32(r2, B, vget_low_f32(q), 1); r3 = vmla_lane_f32(r3, B, vget_high_f32(q), 1);
    vst1q_f32(&o[i].x, vcombine_f32(r0, vget_low_f32(u))); o[i].c = col; vst1q_f32(&o[i + 1].x, vcombine_f32(r1, vget_high_f32(u))); o[i + 1].c = col; vst1q_f32(&o[i + 2].x, vcombine_f32(r2, vget_low_f32(w))); o[i + 2].c = col; vst1q_f32(&o[i + 3].x, vcombine_f32(r3, vget_high_f32(w))); o[i + 3].c = col; }
#endif
  for (; i < n; i++) { float x = pos[i].x, y = pos[i].y; o[i] = {m.a * x + m.b * y + m.tx, m.d * x + m.e * y + m.ty, uv[i].x, uv[i].y, col}; } }

template <class F> static inline uint32_t fast_ui(const FAff& m, const FUiv* p, size_t n, bool plain, F tint, FVtx* o, float box[4]) { // points of the interface with their own colours; box: smallest and largest x and y. Returns the highest bits of all opacities
  uint32_t last = n ? ~p[0].c : 0, out = 0, al = 0; auto col = [&](uint32_t c) { if (c != last) { last = c; out = plain ? c : tint(c); al |= out; } return out; }; size_t i = 0;
#ifdef __ARM_NEON
  const float32x2_t A = {m.a, m.d}, B = {m.b, m.e}, C = {m.c, m.f}, T = {m.tx, m.ty}; float32x2_t lo = vdup_n_f32(1e9f), hi = vdup_n_f32(-1e9f);
  for (; i + 2 <= n; i += 2) { float32x4_t p0 = vld1q_f32(&p[i].x), p1 = vld1q_f32(&p[i + 1].x); __builtin_prefetch(&p[i + 6]); float32x2_t v0 = vld1_dup_f32(&p[i].v), v1 = vld1_dup_f32(&p[i + 1].v); float32x2_t r0 = vmla_lane_f32(T, A, vget_low_f32(p0), 0), r1 = vmla_lane_f32(T, A, vget_low_f32(p1), 0);
    r0 = vmla_lane_f32(r0, B, vget_low_f32(p0), 1); r1 = vmla_lane_f32(r1, B, vget_low_f32(p1), 1); r0 = vmla_lane_f32(r0, C, vget_high_f32(p0), 0); r1 = vmla_lane_f32(r1, C, vget_high_f32(p1), 0); float32x2_t u0 = vext_f32(vget_high_f32(p0), v0, 1), u1 = vext_f32(vget_high_f32(p1), v1, 1);
    uint32_t c0 = col(p[i].c); o[i].c = c0; uint32_t c1 = col(p[i + 1].c); o[i + 1].c = c1; lo = vmin_f32(lo, vmin_f32(r0, r1)); hi = vmax_f32(hi, vmax_f32(r0, r1)); vst1q_f32(&o[i].x, vcombine_f32(r0, u0)); vst1q_f32(&o[i + 1].x, vcombine_f32(r1, u1)); }
  vst1_f32(box, lo); vst1_f32(box + 2, hi);
#else
  box[0] = box[1] = 1e9f; box[2] = box[3] = -1e9f;
#endif
  for (; i < n; i++) { const FUiv& q = p[i]; float x = m.a * q.x + m.b * q.y + m.c * q.z + m.tx, y = m.d * q.x + m.e * q.y + m.f * q.z + m.ty; o[i] = {x, y, q.u, q.v, col(q.c)}; box[0] = std::min(box[0], x); box[1] = std::min(box[1], y); box[2] = std::max(box[2], x); box[3] = std::max(box[3], y); } return al >> 24; }

static inline void fast_menu(const FVtx* v, size_t n, FVtx* o) { // the port's own menus: pixels of a 960 x 540 picture, from its top left
  size_t i = 0;
#ifdef __ARM_NEON
  const float32x4_t K = {1 / 480.f, -1 / 270.f, 1, 1}, T = {-1, 1, 0, 0}; for (; i + 2 <= n; i += 2) { float32x4_t p = vld1q_f32(&v[i].x), q = vld1q_f32(&v[i + 1].x); uint32_t c = v[i].c, e = v[i + 1].c; p = vmlaq_f32(T, p, K); q = vmlaq_f32(T, q, K); vst1q_f32(&o[i].x, p); o[i].c = c; vst1q_f32(&o[i + 1].x, q); o[i + 1].c = e; }
#endif
  for (; i < n; i++) o[i] = {v[i].x * (1 / 480.f) - 1, 1 - v[i].y * (1 / 270.f), v[i].u, v[i].v, v[i].c}; }

static inline void fast_box(const FP2* p, int n, float box[4]) { // smallest and largest x and y
  int i = 0; box[0] = box[1] = 1e9f; box[2] = box[3] = -1e9f;
#ifdef __ARM_NEON
  if (n >= 4) { float32x4_t lo = vdupq_n_f32(1e9f), hi = vdupq_n_f32(-1e9f); for (; i + 4 <= n; i += 4) { float32x4_t a = vld1q_f32(&p[i].x), b = vld1q_f32(&p[i + 2].x); __builtin_prefetch(&p[i + 16]); lo = vminq_f32(lo, vminq_f32(a, b)); hi = vmaxq_f32(hi, vmaxq_f32(a, b)); } vst1_f32(box, vmin_f32(vget_low_f32(lo), vget_high_f32(lo))); vst1_f32(box + 2, vmax_f32(vget_low_f32(hi), vget_high_f32(hi))); }
#endif
  for (; i < n; i++) { box[0] = std::min(box[0], p[i].x); box[1] = std::min(box[1], p[i].y); box[2] = std::max(box[2], p[i].x); box[3] = std::max(box[3], p[i].y); } }

static inline void fast_turn(const FP2* s, FP2* p, int n, const FAff& m, float box[4]) { // flat points, from s to p (which may be the same); box: smallest and largest x and y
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

static inline void fast_mix(float* __restrict d, const float* __restrict s, float w, const float* __restrict t, float z, int n, bool add) { // d = s w + t z, or the same added to d; t may be missing
  int i = 0;
#ifdef __ARM_NEON
  const float32x2_t W = {w, z};
  if (t) { if (add) for (; i + 8 <= n; i += 8) { float32x4_t a = vld1q_f32(d + i), b = vld1q_f32(d + i + 4); __builtin_prefetch(s + i + 24); __builtin_prefetch(t + i + 24); __builtin_prefetch(d + i + 24); a = vmlaq_lane_f32(a, vld1q_f32(s + i), W, 0); b = vmlaq_lane_f32(b, vld1q_f32(s + i + 4), W, 0); a = vmlaq_lane_f32(a, vld1q_f32(t + i), W, 1); b = vmlaq_lane_f32(b, vld1q_f32(t + i + 4), W, 1); vst1q_f32(d + i, a); vst1q_f32(d + i + 4, b); }
    else for (; i + 8 <= n; i += 8) { __builtin_prefetch(s + i + 24); __builtin_prefetch(t + i + 24); float32x4_t a = vmulq_lane_f32(vld1q_f32(s + i), W, 0), b = vmulq_lane_f32(vld1q_f32(s + i + 4), W, 0); a = vmlaq_lane_f32(a, vld1q_f32(t + i), W, 1); b = vmlaq_lane_f32(b, vld1q_f32(t + i + 4), W, 1); vst1q_f32(d + i, a); vst1q_f32(d + i + 4, b); } }
  else if (add) for (; i + 8 <= n; i += 8) { __builtin_prefetch(s + i + 24); __builtin_prefetch(d + i + 24); float32x4_t a = vmlaq_lane_f32(vld1q_f32(d + i), vld1q_f32(s + i), W, 0), b = vmlaq_lane_f32(vld1q_f32(d + i + 4), vld1q_f32(s + i + 4), W, 0); vst1q_f32(d + i, a); vst1q_f32(d + i + 4, b); }
  else if (w == 1) { memcpy(d, s, (size_t)n * 4); return; }
  else for (; i + 8 <= n; i += 8) { __builtin_prefetch(s + i + 24); float32x4_t a = vmulq_lane_f32(vld1q_f32(s + i), W, 0), b = vmulq_lane_f32(vld1q_f32(s + i + 4), W, 0); vst1q_f32(d + i, a); vst1q_f32(d + i + 4, b); }
#endif
  for (; i < n; i++) d[i] = (add ? d[i] : 0) + s[i] * w + (t ? t[i] * z : 0); }

static inline void fast_side(const FP2* p, int n, const float* lim, uint8_t* o) { // on which sides of a rectangle (left, bottom, right, top) each point lies: 1 left of it, 2 below, 4 right of it, 8 above
  int i = 0;
#ifdef __ARM_NEON
  const float32x4_t l = vdupq_n_f32(lim[0]), b = vdupq_n_f32(lim[1]), r = vdupq_n_f32(lim[2]), t = vdupq_n_f32(lim[3]); const uint32x4_t k1 = vdupq_n_u32(1), k2 = vdupq_n_u32(2), k4 = vdupq_n_u32(4), k8 = vdupq_n_u32(8);
  for (; i + 8 <= n; i += 8) { __builtin_prefetch(&p[i + 16]); uint16x4_t h[2]; for (int k = 0; k < 2; k++) { const float32x4x2_t q = vld2q_f32(&p[i + k * 4].x); h[k] = vmovn_u32(vorrq_u32(vorrq_u32(vandq_u32(vcltq_f32(q.val[0], l), k1), vandq_u32(vcltq_f32(q.val[1], b), k2)), vorrq_u32(vandq_u32(vcgtq_f32(q.val[0], r), k4), vandq_u32(vcgtq_f32(q.val[1], t), k8)))); } vst1_u8(o + i, vmovn_u16(vcombine_u16(h[0], h[1]))); }
#endif
  for (; i < n; i++) o[i] = (uint8_t)((p[i].x < lim[0]) | (p[i].y < lim[1]) << 1 | (p[i].x > lim[2]) << 2 | (p[i].y > lim[3]) << 3); }

// points that always lie in the same cells of their grid (g, w points in a row), sorted by cell. r: for each cell its number, how many points follow (and in the two highest bits how it is mixed: 0 evenly from its four corners, 1 or 2 as the triangle at its first or last corner), and where each of them goes in o; f: their places inside of the cell. One small matrix serves the whole run
static inline void fast_runs(const FP2* g, int w, const uint16_t* r, const FP2* f, int n, FP2* o, float box[4]) {
  const FP2* end = f + n;
#ifdef __ARM_NEON
  float32x4_t lo = vdupq_n_f32(1e9f), hi = vdupq_n_f32(-1e9f); while (f < end) { const FP2* a = g + r[0]; int m = r[1] & 0x3fff; const unsigned kind = r[1] >> 14; r += 2; const float32x4_t ab = vld1q_f32(&a->x), cd = vld1q_f32(&a[w].x); const float32x2_t A = vget_low_f32(ab), B = vget_high_f32(ab), C = vget_low_f32(cd), D = vget_high_f32(cd); float32x2_t T = A, X = vsub_f32(B, A), Y = vsub_f32(C, A), Z = vdup_n_f32(0); if (!kind) Z = vsub_f32(vsub_f32(D, C), X); else if (kind == 2) { T = vsub_f32(vadd_f32(B, C), D); X = vsub_f32(D, C); Y = vsub_f32(D, B); }
    for (; m >= 4; m -= 4, f += 4, r += 4) { __builtin_prefetch(f + 12); const float32x4_t p = vld1q_f32(&f[0].x), q = vld1q_f32(&f[2].x), pp = vmulq_f32(p, vrev64q_f32(p)), qq = vmulq_f32(q, vrev64q_f32(q)); FP2 *o0 = o + r[0], *o1 = o + r[1], *o2 = o + r[2], *o3 = o + r[3];
      float32x2_t r0 = vmla_lane_f32(T, X, vget_low_f32(p), 0), r1 = vmla_lane_f32(T, X, vget_high_f32(p), 0), r2 = vmla_lane_f32(T, X, vget_low_f32(q), 0), r3 = vmla_lane_f32(T, X, vget_high_f32(q), 0); r0 = vmla_lane_f32(r0, Y, vget_low_f32(p), 1); r1 = vmla_lane_f32(r1, Y, vget_high_f32(p), 1); r2 = vmla_lane_f32(r2, Y, vget_low_f32(q), 1); r3 = vmla_lane_f32(r3, Y, vget_high_f32(q), 1);
      r0 = vmla_lane_f32(r0, Z, vget_low_f32(pp), 0); r1 = vmla_lane_f32(r1, Z, vget_high_f32(pp), 0); r2 = vmla_lane_f32(r2, Z, vget_low_f32(qq), 0); r3 = vmla_lane_f32(r3, Z, vget_high_f32(qq), 0); const float32x4_t u = vcombine_f32(r0, r1), v = vcombine_f32(r2, r3); lo = vminq_f32(lo, vminq_f32(u, v)); hi = vmaxq_f32(hi, vmaxq_f32(u, v)); vst1_f32(&o0->x, r0); vst1_f32(&o1->x, r1); vst1_f32(&o2->x, r2); vst1_f32(&o3->x, r3); }
    for (; m > 0; m--, f++, r++) { const float32x2_t p = vld1_f32(&f->x), pp = vmul_f32(p, vrev64_f32(p)); const float32x2_t q = vmla_lane_f32(vmla_lane_f32(vmla_lane_f32(T, X, p, 0), Y, p, 1), Z, pp, 0); const float32x4_t u = vcombine_f32(q, q); lo = vminq_f32(lo, u); hi = vmaxq_f32(hi, u); vst1_f32(&o[*r].x, q); } }
  vst1_f32(box, vmin_f32(vget_low_f32(lo), vget_high_f32(lo))); vst1_f32(box + 2, vmax_f32(vget_low_f32(hi), vget_high_f32(hi)));
#else
  box[0] = box[1] = 1e9f; box[2] = box[3] = -1e9f; while (f < end) { const FP2 *a = g + r[0], A = a[0], B = a[1], C = a[w], D = a[w + 1]; const int m = r[1] & 0x3fff, kind = r[1] >> 14; r += 2; FP2 T = A, X{B.x - A.x, B.y - A.y}, Y{C.x - A.x, C.y - A.y}, Z{0, 0}; if (!kind) Z = {D.x - C.x - X.x, D.y - C.y - X.y}; else if (kind == 2) { T = {B.x + C.x - D.x, B.y + C.y - D.y}; X = {D.x - C.x, D.y - C.y}; Y = {D.x - B.x, D.y - B.y}; }
    for (int i = 0; i < m; i++, f++, r++) { const float z = f->x * f->y, x = T.x + X.x * f->x + Y.x * f->y + Z.x * z, y = T.y + X.y * f->x + Y.y * f->y + Z.y * z; o[*r] = {x, y}; box[0] = std::min(box[0], x); box[1] = std::min(box[1], y); box[2] = std::max(box[2], x); box[3] = std::max(box[3], y); } }
#endif
}

// points through a grid of cells, from s to p (which may be the same); quad: the four corners of a cell are mixed evenly, otherwise a cell is two triangles. far(from, to) moves a point that lies outside; ring() gives the grid with one more row of points around it, for all of them that lie less than two grids away. box: smallest and largest x and y of the result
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
