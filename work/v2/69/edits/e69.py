import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('engine/ride.cpp','#include "life.h"\n#include <deque>\n','#include "life.h"\n#include "parts.h"\n#include <deque>\n')
sub('engine/ride.cpp','int dash_price() {','''// The original never gives back what a bump takes: the courier stays where the lamp has pushed them to, and the third one carries them out of the picture; hardly anybody gets home. Here they work their way back, stand further left the faster it gets (more road to see), keep a dash's speed when they jump, slip past everything while they dash, and don't leave the picture at the top
static float dashing, freeFor, lastX; static bool old_rules() {
#ifndef __vita__
  static bool b = getenv("RIDE_OLD"); return b; // tests: how it was
#else
  return false;
#endif
}
static Mono* road() { static TypeInfo* t = find_type("", "landscape_flappy_bird"); return t ? script_of(t) : nullptr; } static float* road_speed() { Mono* m = road(); static const FieldMeta* f = m ? find_field(m->mt, "speed") : nullptr; return m && f ? (float*)((char*)W(m) + f->off) : nullptr; }
static void place(Transform* t, V2* v, float dt) {
  float* s = road_speed(); if (!s || !v) return; *s -= std::min(*s, .13f - RAMP) * dt * (*s < 20); const V3 p = t->lp; const float home = AHEAD * clamp01((*s - 3) / 8); const bool held = p.x < lastX - .25f * *s * dt; lastX = p.x; freeFor = held ? 0 : freeFor + dt; dashing = std::max(0.f, dashing - 8 * dt);
  float want = 0; if (freeFor > .25f) { const float d = home - p.x; want = d > 0 ? std::min(BACK, d * 1.5f) : std::max(-.8f, d * .5f); } v->x = std::max(want, dashing); if (p.y > 4.2f && v->y > 0) v->y = 0; if (p.y > 4.4f) t->set_lp({p.x, 4.4f, p.z}); }
int dash_price() {''')
sub('engine/ride.cpp','if (Transform* t = bird()) { fx_burst(FX_PUFF, spot(t->world().t), 9, .8f); play_sound(BL_POP, .8f); } }','if (!old_rules()) dashing = 6.5f; if (Transform* t = bird()) { fx_burst(FX_PUFF, spot(t->world().t), 9, .8f); play_sound(BL_POP, .8f); } }')
sub('engine/ride.cpp','if (!on) { on = true; shield','if (!on) { on = true; dashing = freeFor = lastX = 0; shield')
sub('engine/ride.cpp','V2* v = body_speed(t->go); const int sky = sky_now(); if (v) { if (sky == SKY_RAIN)','V2* v = body_speed(t->go); const int sky = sky_now(); if (!old_rules()) place(t, v, dt); if (v) { if (sky == SKY_RAIN)')
sub('engine/ride.cpp','if (ui_in.now < safeUntil) { g_ghost = t->go; t->go->veil = fmod(ui_in.now, .2) < .1; }','if (ui_in.now < safeUntil) { g_ghost = t->go; t->go->veil = fmod(ui_in.now, .2) < .1; } else if (dashing > .5f) { g_ghost = t->go; t->go->veil = 0; }')
