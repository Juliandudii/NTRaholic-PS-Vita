# e78: test command "shapes": every shape that can be hit, beside what is drawn on it
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('engine/phys2d.cpp','UObj* make_physics(int c) {','''#ifndef __vita__
void col_list() { // tests: shapes that can be hit, and the box of the drawing beside them
  links(); for (Col* k : cols) { k->shape(); const char* kind = k->cls == C_CircleCollider2D ? "circle" : k->cls == C_BoxCollider2D ? "box" : k->cls == C_CapsuleCollider2D ? "capsule" : "polygon"; V2 a{1e9f, 1e9f}, b{-1e9f, -1e9f}; for (Comp* q : k->go->comps) if (q->cls == C_SpriteRenderer && ((SpriteRenderer*)q)->sprite) { Sprite* s = L(((SpriteRenderer*)q)->sprite); for (V2 c : {s->bmin, s->bmax, V2{s->bmin.x, s->bmax.y}, V2{s->bmax.x, s->bmin.y}}) { V3 w = k->go->tr->world().pt({c.x, c.y, 0}); a.x = std::min(a.x, w.x); a.y = std::min(a.y, w.y); b.x = std::max(b.x, w.x); b.y = std::max(b.y, w.y); } }
    LOG("[shape] %s tag %d %s%s at %.2f,%.2f: %.2f,%.2f .. %.2f,%.2f%s", k->go->name.c_str(), k->go->tag, kind, k->trig ? " trigger" : "", k->go->tr->world().t.x, k->go->tr->world().t.y, k->lo.x, k->lo.y, k->hi.x, k->hi.y, a.x < 1e8f ? fmt(" drawn %.2f,%.2f .. %.2f,%.2f", a.x, a.y, b.x, b.y).c_str() : ""); } }
#endif
UObj* make_physics(int c) {''')
sub('host/main.cpp','if (e.cmd == "boxes") {','if (e.cmd == "shapes") { void col_list(); col_list(); } if (e.cmd == "boxes") {')
