# e70: the ride's final values; a dash never ends inside a lamp; the finishing fanfare; what the page says about the dash
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
R='engine/ride.cpp'
s=open('/home/user/ntraholic-vita-port/port/'+R).read(); a=s.index('#ifndef __vita__\nstatic float knob'); b=s.index('#endif\n',a)+7; s=s[:a]+'static const float AHEAD = -1.5f, BACK = 1.2f; // where the courier stands at full speed, and how fast they get back there\n'+s[b:]; open('/home/user/ntraholic-vita-port/port/'+R,'w').write(s)
sub(R,'*s -= std::min(*s, .13f - RAMP) * dt * (*s < 20); ','')
sub(R,'dashing = 6.5f; if (Transform* t = bird())','dashing = 5.5f; if (Transform* t = bird())')
sub(R,'#include "life.h"\n#include "parts.h"','#include "life.h"\n#include "parts.h"\nbool body_inside(GameObject* g); // phys2d.cpp')
sub(R,'static float dashing, freeFor, lastX;','static float dashing, freeFor, lastX, passing, rode;')
sub(R,'else if (dashing > .5f) { g_ghost = t->go; t->go->veil = 0; } else if (g_ghost) { g_ghost = nullptr; t->go->veil = 0; }','else if (dashing > .5f) { g_ghost = t->go; t->go->veil = 0; passing = .8f; } else if (g_ghost && passing > 0 && body_inside(t->go)) passing -= dt; /* not solid again before they are out of it */ else if (g_ghost) { g_ghost = nullptr; t->go->veil = 0; }')
sub(R,'if (!r || !r->f_playing) { if (on) { on = false; way.clear();','if (!r || !r->f_playing) { if (on) { on = false; way.clear(); if (r && rode > 88 && !old_rules()) guard("fanfare", [&] { if (Obj* s = SF_sound_manager_flappy_bird.f_instance) if (raw(s)) sound_manager_flappy_bird_success(s); }); /* the original asks for a countdown of exactly 85, which never comes, so nobody ever heard it */')
sub(R,'if (app_frozen() || dt <= 0) return;\n','if (app_frozen() || dt <= 0) return; rode = r->f_countdown;\n')
sub(R,'dashing = freeFor = lastX = 0;','dashing = freeFor = lastX = passing = rode = 0;')
sub('engine/phys2d.cpp','GameObject* pick2d(','bool body_inside(GameObject* g) { links(); static std::vector<Col*> own; own.clear(); for (Col* c : cols) if (c->body && c->body->go == g && !c->trig) { c->shape(); own.push_back(c); } if (own.empty()) return false; for (Col* k : cols) { if (k->trig || !k->go->tag || (k->body && k->body->go == g)) continue; k->shape(); V2 n; float d; for (Col* c : own) if (overlap(c, k, n, d, true)) return true; } return false; } // in something solid that it may pass as a ghost\nGameObject* pick2d(')
sub('engine/games.cpp','" parcels, gets you forward"','" parcels, slips past everything"')
