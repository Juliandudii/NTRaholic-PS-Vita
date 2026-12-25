# e79: the battle: only the ship's core can be hit, hearts are caught from a little further away
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
Q='engine/phys2d.cpp'
sub(Q,'std::vector<Shape> s; V2 lo{0, 0}, hi{0, 0}; Body* body = nullptr;','std::vector<Shape> s; V2 lo{0, 0}, hi{0, 0}; Body* body = nullptr; float grown = 1; /* against the original */')
sub(Q,'#ifndef __vita__\nvoid col_list() {','''void col_size(GameObject* g, float k) { // a larger or smaller shape around the same middle; what is made from this object later has it too
  for (Comp* c : g->comps) if (c->cls == C_PolygonCollider2D) { Col* q = (Col*)c; const float r = k / q->grown; if (r == 1) continue; q->grown = k; V2 a{1e9f, 1e9f}, b{-1e9f, -1e9f}; for (auto& t : q->tris) for (V2 p : t) { a = {std::min(a.x, p.x), std::min(a.y, p.y)}; b = {std::max(b.x, p.x), std::max(b.y, p.y)}; } const V2 m = (a + b) * .5f; for (auto* v : {&q->tris, &q->paths}) for (auto& t : *v) for (V2& p : t) p = m + (p - m) * r; q->fresh = false; } }
#ifndef __vita__
void col_list() {''')
sub('engine/fixes.cpp','extern "C" { uint8_t foe_moves(Obj* o)','''// The shapes that can be hit followed every line of the drawings, wing tips and all. Now it is the ship's core that counts, and hearts are caught from a little further away
void battle_fair() { if (as_it_was()) return; auto size = [](Obj* o, float k) { if (UObj* u = o ? raw(o) : nullptr) if (u->cls == C_GameObject) col_size(L((GameObject*)u), k); }; if (Mono* m = script_of(&TI_game_manager_shooting_game)) { auto* g = (O_game_manager_shooting_game*)W(m); size(g->f_hearts, 1.8f); if (ArrObj* a = (ArrObj*)g->f_players) for (int i = 0; i < a->len; i++) size(arr_data<Obj*>(a)[i], .78f); } if (Mono* m = script_of(&TI_real_player_controlller)) col_size(m->go, .78f); }
extern "C" { uint8_t foe_moves(Obj* o)''')
sub('engine/games.cpp','if (kind == G_FIGHT) steerHint = ui_in.now + 7;','if (kind == G_FIGHT) { steerHint = ui_in.now + 7; void battle_fair(); battle_fair(); }')
sub('engine/fixes.cpp','#include "home.h"\n','#include "home.h"\nvoid col_size(GameObject* g, float k); // phys2d.cpp\n')
