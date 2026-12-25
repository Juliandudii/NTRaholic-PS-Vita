import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
L='engine/land.cpp'; H='engine/land.h'; R='engine/render.cpp'; W='engine/weather.cpp'; A='engine/app.cpp'
# ---- land.h
sub(H,'bool land_on();\n','bool land_on(); void land_frame(); /* before a picture is put together */ const std::vector<Renderer*>* land_around(); /* inside the bar of the night market: its street, which the game switches off there, goes on around the room */\n')
sub(H,'const std::vector<LandStrip>& land_house(float& foot);','const std::vector<LandStrip>& land_house(float& foot); const std::vector<V2>& land_edge(); /* the line where the game\'s own ground meets the surroundings */')
sub(H,'void app_land(float alpha); // app.cpp: the weather between the surroundings and the rooms','void app_land(float alpha); void app_around(); // app.cpp: the weather between the surroundings and the rooms, and in the street around the bar')
# ---- land.cpp: version 3 of the facts
sub(L,'float ax, ay, unit, world[4], middle[4], nearest, furthest; uint32_t flat[4]; std::vector<Size> sizes; float foot; std::vector<LandStrip> house;','float ax, ay, unit, world[4], middle[4], nearest, furthest; uint8_t looks[4]; /* which one is seen at which time of day */ uint32_t flat[4]; std::vector<Size> sizes; float foot; std::vector<LandStrip> house; std::vector<V2> edge;')
sub(L,'if (num() != 2) return false;','if (num() != 3) return false;')
sub(L,'get(&l.ax, sizeof(float) * 13); get(l.flat, 16);','get(&l.ax, sizeof(float) * 13); get(l.looks, 4); get(l.flat, 16); for (uint8_t& k : l.looks) k &= 3;')
sub(L,'l.house.push_back(s); } get(&l.gk, 16);','l.house.push_back(s); } for (uint32_t k = num(); ok && k; k--) { V2 p; get(&p, sizeof p); l.edge.push_back({l.ax + p.x * l.unit, l.ay - p.y * l.unit}); } get(&l.gk, 16);')
sub(L,'return land ? land->house : none; }','return land ? land->house : none; } const std::vector<V2>& land_edge() { static const std::vector<V2> none; return land ? land->edge : none; }')
sub(L,'static int look() { return life_time(); }','static int look() { return land->looks[life_time() & 3]; }')
# which picture is replaced where
s=open(P+L).read(); a=s.index('void land_scene(const std::string& scene) {'); b=s.index('static Texture* square('); s=s[:a]+'''// An object of the scene that is asked for again and again: looked up by its number, because the game may have thrown it away
namespace { struct Ref { int id = 0; uint32_t born = 0; void set(UObj* o) { id = o ? o->id : 0; born = o ? o->born : 0; } UObj* get() const { UObj* o = id ? by_id(id) : nullptr; return o && !o->dead && o->born == born ? o : nullptr; } }; }
static Ref photo, road, room, outside; static bool inside; static std::vector<Ref> around; static std::vector<Renderer*> aroundNow;
static GameObject* thing(const Ref& r) { return (GameObject*)r.get(); }
void land_scene(const std::string& scene) { // the picture that stood behind the room makes room for it
  land = nullptr; shown.size = -1; before = 0; inside = false; around.clear(); aroundNow.clear(); for (Ref* r : {&photo, &road, &room, &outside}) r->set(nullptr); const auto& all = build_scenes(); const int n = scene == all[1] ? 1 : scene == all[2] ? 2 : scene == all[3] ? 3 : scene == all[7] ? 7 : 0; if (!n) return; static const char* const NAME[] = {"", "market", "home", "balcony", "", "", "", "inn"};
  Transform* t = nullptr; if (n == 2 || n == 3) { static TypeInfo* const k = find_type("", "background_home"); if (Mono* m = k ? script_of(k, false) : nullptr) t = m->go->tr; } else t = game_at(n == 1 ? "UI/Canvas/background" : "All UI/Canvas/background"); if (!t) return;
  for (Land& l : lands) if (!strcmp(l.scene, NAME[n])) land = &l; if (!land) return; photo.set(t->go); t->go->veil = L_LAND; if (n == 1) { auto find = [](Ref& r, const char* path) { if (Transform* q = game_at(path)) r.set(q->go); }; find(outside, "sprite/out_buildings"); find(road, "sprite/out_buildings/road"); find(room, "sprite/izakaya"); } }
static void gather(Transform* t) { // what stands in the street, without the house whose room is open now, what stands in front of it, the people and the arrows
  for (Transform* k : t->kids) { const std::string& n = k->go->name; bool away = !k->go->self; for (const char* s : {"izakaya", "5", "6", "9", "1 (3)", "blockers", "arrows", "hints", "ppl"}) away |= n == s; if (away) continue; for (Comp* c : k->go->comps) if (c->cls == C_SpriteRenderer && c->enabled) { around.emplace_back(); around.back().set(c); } gather(k); } }
void land_frame() { // the night market: the street is there or the bar inside it, or neither, while the game tells how the first visit begins: then its own picture stays
  if (!land || !road.id) return; GameObject *p = thing(photo), *r = thing(road), *b = thing(room), *o = thing(outside); if (!p || !r || !b || !o) return; const bool street = r->active, in = !street && b->active; p->veil = street || in ? L_LAND : 0; if (in != inside) { inside = in; around.clear(); if (in) gather(o->tr); }
  aroundNow.clear(); for (const Ref& q : around) if (UObj* c = q.get()) aroundNow.push_back((Renderer*)c); }
const std::vector<Renderer*>* land_around() { return land && inside && !aroundNow.empty() ? &aroundNow : nullptr; }
'''+s[b:]; open(P+L,'w').write(s)
# ---- render.cpp
sub(R,'  for (Renderer* r : g_rends) { L(r); if (!(v.mask >> r->go->layer & 1) || r->cls == C_SpriteMask) continue; V3 p = r->go->tr->world().t;','  const std::vector<Renderer*>* around = !cur->rt && c == main_camera() ? land_around() : nullptr; enum { AROUND = 2000 }; // the street around the bar lies below everything, a dark veil on it\n  auto add = [&](Renderer* r, int down) { L(r); if (!(v.mask >> r->go->layer & 1) || r->cls == C_SpriteMask) return; V3 p = r->go->tr->world().t;')
sub(R,'(s->name == "go_balcony" || r->go->name == "sitdown"))) continue; } else if (r->cls == C_MeshRenderer) { if (r->mats.empty() || nul(r->mats[0])) continue; } float d = depth(p); if (d < v.nearZ || d > v.farZ) continue; Material* m = r->mat();','(s->name == "go_balcony" || r->go->name == "sitdown"))) return; } else if (r->cls == C_MeshRenderer) { if (r->mats.empty() || nul(r->mats[0])) return; } float d = depth(p); if (d < v.nearZ || d > v.farZ) return; Material* m = r->mat();')
sub(R,'items.push_back({r->order, q, d, r->serial, r->cls, r}); }\n','items.push_back({r->order - down, q, d, r->serial, r->cls, r}); }; for (Renderer* r : g_rends) add(r, 0); if (around) { for (Renderer* r : *around) add(r, AROUND); items.push_back({-AROUND / 2, 3000, 0, 0, 1003, nullptr}); }\n')
sub(R,'if (d < v.nearZ || d > v.farZ) continue; items.push_back({k == rt || k->over ? k->order : rt->order, 3000, d, k == rt ? 0u : 1u, 1001, k}); }','if (d < v.nearZ || d > v.farZ) continue; int o = k == rt || k->over ? k->order : rt->order; if (around) for (auto& e : k->list) if (e.first->layer == L_LAND) { o -= 2 * AROUND; break; } items.push_back({o, 3000, d, k == rt ? 0u : 1u, 1001, k}); }')
sub(R,'case 1002: draw_walker(v); break; } }','case 1002: draw_walker(v); break; case 1003: { app_around(); St s; s.tex = white_tex(); full_quad(s, rgba({.075f, .09f, .17f, .5f})); break; } } }')
sub(R,'the walking figure", c->go->name.c_str()); return; }','the walking figure", c->go->name.c_str()); return; } if (i.kind == 1003) { LOG("%s: the veil over the street around the bar", c->go->name.c_str()); return; }')
sub(R,'  land_hold(); coverAt = 0; canvases_order();','  land_hold(); land_frame(); coverAt = 0; canvases_order();')
# ---- app.cpp
sub(A,'void app_land(float a) { if (!g_ownUi) return; ui_dead = true; sky_land(a); ui_dead = false; ui_flush(); }','void app_land(float a) { if (!g_ownUi) return; ui_dead = true; sky_land(a); ui_dead = false; ui_flush(); } void app_around() { if (!g_ownUi) return; ui_dead = true; sky_around(); ui_dead = false; ui_flush(); }')
# ---- weather.cpp
sub('engine/life.h','void sky_behind()','void sky_around(); /* the street around the bar while its room is open */ void sky_behind()')
sub(W,'static Eye eye(int place) {\n','static float unit_of(int place) { return 270 / (place == 1 ? 4.f : place == 2 ? 4.86f : 3.24f); } // pixels of that view for one unit of the scene: at home its sprites are half as large again\nstatic Eye eye(int place) {\n')
sub(W,'const float half = place == 1 ? 4.f : place == 2 ? 4.86f : 3.24f, u = 270 / half; const V3 p = c->go->tr->world().t; e.k = half / c->size;','const float u = unit_of(place); const V3 p = c->go->tr->world().t; e.k = 270 / u / c->size;')
sub(W,'void look(const Eye& e) { cut.clear();','void look(const Eye& e, float u) { cut.clear();')
sub(W,'if (!on) return; const float u = land_scale(); auto at','if (!on) return; auto at')
s=open(P+W).read(); a=s.index('    edge.push_back(at(all.front().x0, all.front().top0));'); b=s.index('  float left(V2 q) const {'); s=s[:a]+'''    for (const V2& p : land_edge()) edge.push_back(at(p.x, p.y)); for (const LandStrip& s : all) { const V2 a0 = at(s.x0, s.top0), a1 = at(s.x1, s.top1), b0 = at(s.x0, s.low0), b1 = at(s.x1, s.low1); cut.push_back({a0.x, a1.x, a0.y, (a1.y - a0.y) / (a1.x - a0.x), b0.y, (b1.y - b0.y) / (b1.x - b0.x)}); } }
'''+s[b:]; open(P+W,'w').write(s)
sub(W,'s == build_scenes()[5] ? 5 : 0; }','s == build_scenes()[5] ? 5 : 0; } static bool rooms() { return in_home() || at_inn(); } // there the weather stays outside')
sub(W,'void sky_draw(float a) {\n  const int at = place(); if (!at || a < .02f) return;','static void sky_front(float a) {\n  const int at = place(); if (!at || a < .02f) return;')
sub(W,'void sky_land(float a) { //','void sky_draw(float a) { if (!land_around()) sky_front(a); } void sky_around() { if (!in_menu() && !story_on() && game_now()) sky_front(1); } // it doesn\'t rain into the bar\nvoid sky_land(float a) { //')
sub(W,'const bool home = in_home(); const int k = sky_now(), at = home ? 2 : place(); if (!at) return;','const bool home = rooms(); const int k = sky_now(), at = in_home() ? 2 : home ? 7 : place(); if (!at) return;')
sub(W,'static Dots D; auto open = [](V2 p) { const float u = land_scale(); return land_bare({p.x / u, -p.y / u}); };','static Dots D; const float u = unit_of(at); auto open = [u](V2 p) { return land_bare({p.x / u, -p.y / u}); };')
sub(W,'house.look(e); haze','house.look(e, u); haze')
sub(W,'want = at ? r : in_home() ? r * .22f : 0;','want = rooms() || land_around() ? r * .22f : at ? r : 0;')
sub(W,'audio_rain(want, place() ? 1.f : .25f); }','audio_rain(want, place() && !land_around() ? 1.f : .25f); }')
