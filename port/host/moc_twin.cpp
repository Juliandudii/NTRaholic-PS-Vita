// Two builds of the figures' evaluator side by side, in random poses of every figure: moc_twin <folder of .moc3 files> [poses]
// The file is compiled twice (see the Makefile): with -DTWIN=a and with -DTWIN=b, each with its own copy of moc3.cpp. For an ARM build "b" leaves the vector unit out, so the two ways of every loop are compared
#include <stdint.h>
#include <stddef.h>
#include <math.h>
#include <string.h>
#include <algorithm>
#ifdef PLAIN
#undef __ARM_NEON
#endif
#define JOIN2(a, b) a##_##b
#define JOIN(a, b) JOIN2(a, b)
#define OWN(n) JOIN(TWIN, n)
#define moc3_more OWN(more)
#define moc_open OWN(open)
#define moc3_size OWN(size)
#define moc3_init OWN(init)
#define moc3_begin OWN(begin)
#define moc3_seen OWN(seen)
#define moc3_update OWN(update)
#define moc3_rest OWN(rest)
#define moc3_sort OWN(sort)
#define g_mocEps OWN(eps)
#include "moc3.cpp"
int moc3_more(const Moc&) { return 0; }
struct View { int params, parts, meshes, points; float *param, *partOp, *op; const float *lo, *hi, *def; MV2** pos; const int32_t* n; uint8_t *dyn, *keep; int32_t* order; const float* box; };
void* OWN(make)(const void* d, size_t n) { Moc m; if (!moc_open(d, n, m)) return nullptr; const size_t z = moc3_size(m); uint64_t* mem = new uint64_t[z / 8 + 8];
#ifdef MAIN
  static int turn; if (++turn & 1) { memset(mem, 0, z); Moc3Model* r = moc3_begin(m, mem); for (int i = 0; i < turn % 8; i++) moc3_rest(r, 700); moc3_seen(r); return r; } // every other figure in small steps that are interrupted somewhere, as in the game
#endif
  return moc3_init(m, mem, z); }
void OWN(step)(void* p) { moc3_update((Moc3Model*)p); }
template <class T> static auto box_of(T* r, int) -> decltype((const float*)r->box) { return (const float*)r->box; } template <class T> static const float* box_of(T*, long) { return nullptr; } // an older evaluator has none
void OWN(view)(void* p, View* v) { Moc3Model* r = (Moc3Model*)p; const Moc& m = r->moc; *v = {m.c[MC_PARAM], m.c[MC_PART], m.c[MC_MESH], m.c[MC_UV] / 2, r->param, r->partOp, r->op, m.s<float>(S_PAR_MIN), m.s<float>(S_PAR_MAX), m.s<float>(S_PAR_DEF), r->posPtr, m.s<int32_t>(S_MESH_VN), r->dyn, r->keep, r->renderOrder, box_of(r, 0)}; }
#ifdef MAIN
#include <stdio.h>
#include <stdlib.h>
#include <dirent.h>
#include <string>
#include <vector>
void* b_make(const void* d, size_t n); void b_step(void* p); void b_view(void* p, View* v);
int main(int n, char** a) {
  if (n < 2) { printf("moc_twin <folder of .moc3 files> [poses]\n"); return 1; } const int poses = n > 2 ? atoi(a[2]) : 60; std::vector<std::string> f; if (DIR* d = opendir(a[1])) { while (dirent* e = readdir(d)) if (strstr(e->d_name, ".moc3")) f.push_back(std::string(a[1]) + "/" + e->d_name); closedir(d); } std::sort(f.begin(), f.end());
  uint32_t seed = 12345; auto rnd = [&] { seed = seed * 1664525u + 1013904223u; return (float)(seed >> 8) / 16777216.f; }; long points = 0, parts = 0, same = 0, wrong = 0, boxes = 0; double worst = 0; std::string at;
  for (const std::string& name : f) { FILE* o = fopen(name.c_str(), "rb"); if (!o) continue; std::vector<uint64_t> d; fseek(o, 0, SEEK_END); const size_t z = (size_t)ftell(o); rewind(o); d.resize(z / 8 + 2); if (fread(d.data(), 1, z, o) != z) { fclose(o); continue; } fclose(o); void *p = OWN(make)(d.data(), z), *q = b_make(d.data(), z); if (!p || !q) continue; View u, v;
    for (int k = 0; k <= poses; k++) { OWN(view)(p, &u); b_view(q, &v); if (k) { for (int i = 0; i < u.params; i++) if (rnd() < .4f) { const float r = rnd(), x = r < .1f ? u.lo[i] : r < .2f ? u.hi[i] : r < .3f ? u.def[i] : u.lo[i] + (u.hi[i] - u.lo[i]) * rnd(); u.param[i] = v.param[i] = x; } for (int i = 0; i < u.parts; i++) if (rnd() < .05f) u.partOp[i] = v.partOp[i] = rnd() < .5f ? 1.f : rnd() < .5f ? 0.f : rnd(); OWN(step)(p); b_step(q); }
      float l[4] = {1e9f, 1e9f, -1e9f, -1e9f}; for (int i = 0; i < u.meshes; i++) for (int e = 0; e < u.n[i]; e++) if (u.dyn[i] & 1) { l[0] = std::min(l[0], u.pos[i][e].x); l[1] = std::min(l[1], u.pos[i][e].y); l[2] = std::max(l[2], u.pos[i][e].x); l[3] = std::max(l[3], u.pos[i][e].y); } const double size = std::max(1e-3, (double)std::min(3.f, std::max(l[2] - l[0], l[3] - l[1])));
      for (int i = 0; i < u.meshes; i++) { if ((u.dyn[i] ^ v.dyn[i]) & 1 || u.order[i] != v.order[i] || fabsf(u.op[i] - v.op[i]) > 1e-5f) { wrong++; at = name + ": part " + std::to_string(i) + " is not shown the same way"; } if (!(u.dyn[i] & 1) && !u.keep[i]) continue; parts++; bool eq = true; float b[4] = {1e9f, 1e9f, -1e9f, -1e9f};
        for (int e = 0; e < u.n[i]; e++) { const MV2 &x = u.pos[i][e], &y = v.pos[i][e]; points++; eq &= !memcmp(&x, &y, sizeof x); const double g = std::max(fabs((double)x.x - y.x), fabs((double)x.y - y.y)) / std::max(size, (double)std::max(fabsf(y.x), fabsf(y.y))); if (!(g <= worst)) { worst = g; at = name + ": part " + std::to_string(i) + ", pose " + std::to_string(k); } b[0] = std::min(b[0], x.x); b[1] = std::min(b[1], x.y); b[2] = std::max(b[2], x.x); b[3] = std::max(b[3], x.y); } same += eq; if (u.box && u.n[i] && memcmp(b, u.box + i * 4, sizeof b)) boxes++; } } }
  printf("%zu figures, %ld parts, %ld points: %ld parts the same to the last bit, largest difference %.2g of a figure (%s); %ld parts shown differently, %ld wrong rectangles\n", f.size(), parts, points, same, worst, at.c_str(), wrong, boxes); return wrong || boxes || worst > 2e-5; }
#endif
