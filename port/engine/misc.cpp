// Small native parts: animation curves, RectOffset, trails, particles, post-processing stand-ins.
#include "gfx.h"
#include "parts.h"
UObj* make_part(int c) { UObj* o = make_physics(c); if (!o) o = make_audio(c); if (!o) o = make_anim(c); if (!o) o = make_font(c); return o; }

// ---- AnimationCurve; without keys on both sides the first or last value holds
void* curve_read(Rd& r) { Curve* c = new Curve; uint32_t n = r.count(28); if (r.has((size_t)n * 28 + 12)) { c->k.resize(n); if (n) memcpy((void*)c->k.data(), r.p, (size_t)n * 28); r.p += (size_t)n * 28; int32_t w[3]; memcpy(w, r.p, 12); c->pre = w[0]; c->post = w[1]; r.p += 12; } return c; }
void* curve_copy(void* p) { return p ? new Curve(*(Curve*)p) : nullptr; }
float curve_eval(const Curve& c, float t) {
  size_t n = c.k.size(); if (!n) return 0; if (n == 1) return c.k[0].v; float a = c.k[0].t, b = c.k[n - 1].t, d = b - a; if (d <= 0) return c.k[0].v; auto wrap = [&](int m) { float x = t - a; if (m == 1 || m == 3) { x = x - floorf(x / d) * d; } else if (m == 4) { x = x - floorf(x / (2 * d)) * 2 * d; if (x > d) x = 2 * d - x; } else x = x < 0 ? 0 : d; t = a + x; }; if (t < a) { if (c.pre != 0 && c.pre != 2 && c.pre != 8) wrap(c.pre); else return c.k[0].v; } else if (t > b) { if (c.post != 0 && c.post != 2 && c.post != 8) wrap(c.post); else return c.k[n - 1].v; }
  size_t i = 0, j = n - 1; while (j - i > 1) { size_t m = (i + j) / 2; if (c.k[m].t <= t) i = m; else j = m; } const Keyf &p = c.k[i], &q = c.k[j]; float dt = q.t - p.t; if (dt <= 0) return q.v; if (std::isinf(p.out) || std::isinf(q.in)) return t >= q.t ? q.v : p.v; float x = (t - p.t) / dt;
  if ((p.wm & 2) || (q.wm & 1)) { float w0 = p.wm & 2 ? p.ow : 1.f / 3, w1 = q.wm & 1 ? q.iw : 1.f / 3, lo = 0, hi = 1, s = x; for (int it = 0; it < 24; it++) { s = (lo + hi) / 2; float u = 1 - s, bx = 3 * u * u * s * w0 + 3 * u * s * s * (1 - w1) + s * s * s; if (bx < x) lo = s; else hi = s; } float u = 1 - s, v0 = p.v + p.out * dt * w0, v1 = q.v - q.in * dt * w1; return u * u * u * p.v + 3 * u * u * s * v0 + 3 * u * s * s * v1 + s * s * s * q.v; }
  float x2 = x * x, x3 = x2 * x; return (2 * x3 - 3 * x2 + 1) * p.v + (x3 - 2 * x2 + x) * p.out * dt + (3 * x2 - 2 * x3) * q.v + (x3 - x2) * q.in * dt; }
struct NatPtr : Obj { void* p; }; static Curve& cv(Obj* o) { Curve* c = (Curve*)((NatPtr*)NN(o))->p; if (!c) throw_ex(&TI_System_NullReferenceException, "curve"); return *c; } static int32_t* ro(Obj* o) { int32_t* p = (int32_t*)((NatPtr*)NN(o))->p; if (!p) throw_ex(&TI_System_NullReferenceException, "RectOffset"); return p; }

// ---- trails and particles
void parts_update(float dt) {
  double now = T_.time; for (Renderer* q : g_rends) { if (q->cls == C_TrailRenderer) { Trail* t = (Trail*)q; while (!t->pts.empty() && now - t->pts.front().t > t->time) t->pts.erase(t->pts.begin()); if (!t->emitting) continue; V3 p = t->go->tr->world().t; if (t->pts.size() < 2 || len(p - t->pts[t->pts.size() - 2].p) >= t->minDist) t->pts.push_back({p, now}); else t->pts.back() = {p, now}; }
    else if (q->cls == C_ParticleSystemRenderer) { Particles* s = comp<Particles>(q->go, C_ParticleSystem); if (!s) continue; float d = dt * s->sim; for (size_t i = 0; i < s->pts.size();) { auto& p = s->pts[i]; p.t += d; if (p.t >= p.life) { s->pts[i] = s->pts.back(); s->pts.pop_back(); } else { p.p = p.p + p.v * d; i++; } } if (!s->playing) continue; s->clock += d; if (s->clock > s->dur && !s->loop) { s->playing = false; continue; }
      s->acc += s->rate * d; static uint32_t seed = 1; auto rnd = [&] { seed = seed * 1664525u + 1013904223u; return (float)(seed >> 8) / 16777216.f; }; const Aff& w = s->go->tr->world(); while (s->acc >= 1) { s->acc -= 1; if ((int)s->pts.size() >= s->maxN) continue; float a = rnd() * 6.2831853f, k = sqrtf(rnd()), sp = s->angle * .0174533f * k; V3 o = {cosf(a) * k * s->radius, sinf(a) * k * s->radius, 0}, v = {cosf(a) * sinf(sp), sinf(a) * sinf(sp), cosf(sp)}; s->pts.push_back({w.pt(o), norm(w.dir(v)) * s->speed, 0, s->life, s->size, 0}); } } } }
void Particles::on_enable() { if (playing) { clock = acc = 0; } } void Particles::on_disable() { pts.clear(); }

// Native objects of old scenes stay small (pictures are freed by the texture budget), so nothing more is needed here.


extern "C" {
float U(AnimationCurve_Evaluate)(Obj* o, float t) { return curve_eval(cv(o), t); } int32_t U(AnimationCurve_get_length)(Obj* o) { return (int32_t)cv(o).k.size(); }
static_assert(sizeof(V_UnityEngine_Keyframe) == 28, "keyframe"); intptr_t U(AnimationCurve_Internal_Create)(Obj* k) { Curve* c = new Curve; if (k) { c->k.resize(((Arr*)k)->len); if (!c->k.empty()) memcpy((void*)c->k.data(), ((Arr*)k)->data, c->k.size() * 28); } return (intptr_t)c; } void U(AnimationCurve_SetKeys)(Obj* o, Obj* k) { Curve& c = cv(o); c.k.resize(((Arr*)NN(k))->len); if (!c.k.empty()) memcpy((void*)c.k.data(), ((Arr*)k)->data, c.k.size() * 28); }
Obj* U(AnimationCurve_GetKeys)(Obj* o) { Curve& c = cv(o); Obj* a = new_arr_(arr_type(&TI_UnityEngine_Keyframe), (uint32_t)c.k.size()); if (!c.k.empty()) memcpy(((Arr*)a)->data, (void*)c.k.data(), c.k.size() * 28); return a; }
uint8_t U(AnimationCurve_Internal_Equals)(Obj* o, intptr_t b) { Curve &c = cv(o), *d = (Curve*)b; if (!d || c.k.size() != d->k.size()) return 0; return c.k.empty() || !memcmp((void*)c.k.data(), (void*)d->k.data(), c.k.size() * 28); }
intptr_t U(RectOffset_InternalCreate)() { return (intptr_t)calloc(4, 4); } int32_t U(RectOffset_get_left)(Obj* o) { return ro(o)[0]; } int32_t U(RectOffset_get_right)(Obj* o) { return ro(o)[1]; } int32_t U(RectOffset_get_top)(Obj* o) { return ro(o)[2]; } int32_t U(RectOffset_get_bottom)(Obj* o) { return ro(o)[3]; } int32_t U(RectOffset_get_horizontal)(Obj* o) { return ro(o)[0] + ro(o)[1]; } int32_t U(RectOffset_get_vertical)(Obj* o) { return ro(o)[2] + ro(o)[3]; }
void U(ParticleSystem_Play_Boolean)(Obj* o, uint8_t) { Particles* p = N<Particles>(o); if (!p->playing) { p->playing = true; p->clock = p->acc = 0; } }
}
