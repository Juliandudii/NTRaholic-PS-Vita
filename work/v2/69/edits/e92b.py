import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
G='engine/gfx.h'; L='engine/land.cpp'; W='engine/weather.cpp'; H='engine/land.h'
sub(G,'int land_slot(int number, int look);','int land_slot(int number, int look); int land_part(int first, int last); void land_want(int part); /* squares that come to memory together, and which ones the present place needs */')
sub(L,'uint32_t gk, gw, gh, gat; /* open ground: a bit for gk x gk pixels */ }; }','uint32_t gk, gw, gh, gat; /* open ground: a bit for gk x gk pixels */ int part = -1; /* where its squares lie in the file, see land_part */ }; }')
sub(L,'if (!ok) lands.clear(); return ok; }','''if (!ok) { lands.clear(); return false; }
  std::vector<std::pair<int, int>> span; for (const Land& l : lands) { std::pair<int, int> p{NONE, -1}; for (const Size& s : l.sizes) for (size_t i = s.at; i < (size_t)s.at + (size_t)s.w * s.h; i++) if (cells[i] != NONE) { p.first = std::min(p.first, (int)cells[i]); p.second = std::max(p.second, (int)cells[i]); } span.push_back(p); }
  for (bool more = true; more;) { more = false; for (auto& p : span) for (auto& q : span) if (p != q && p.first <= q.second && q.first <= p.second) { p = q = {std::min(p.first, q.first), std::max(p.second, q.second)}; more = true; } } // places that share squares
  for (size_t i = 0; i < lands.size(); i++) { for (size_t j = 0; j < i; j++) if (span[j] == span[i]) lands[i].part = lands[j].part; if (lands[i].part < 0) lands[i].part = land_part(span[i].first, span[i].second); } return true; }''')
sub(L,'static Ref photo, road, room, outside; static bool inside;','static Ref photo, road, room, outside, pool[2]; static const Land* inn[2]; /* its upper floor, cut open, and the same house with its roof, seen from the baths */ static bool inside;')
sub(L,'for (Ref* r : {&photo, &road, &room, &outside}) r->set(nullptr);','for (Ref* r : {&photo, &road, &room, &outside, &pool[0], &pool[1]}) r->set(nullptr); inn[0] = inn[1] = nullptr;')
sub(L,'if (!land) return; photo.set(t->go); t->go->veil = L_LAND; if (n == 1) { auto find = [](Ref& r, const char* path) { if (Transform* q = game_at(path)) r.set(q->go); }; find(outside,','if (!land) return; land_want(land->part); photo.set(t->go); t->go->veil = L_LAND; auto find = [](Ref& r, const char* path) { if (Transform* q = game_at(path)) r.set(q->go); };\n  if (n == 7) { for (const Land& l : lands) if (!strcmp(l.scene, "bath")) { inn[0] = land; inn[1] = &l; } find(pool[0], "Sprite/background/onsen1+2/onsen_female"); find(pool[1], "Sprite/background/onsen1+2/onsen_male"); land_frame(); }\n  if (n == 1) { find(outside,')
sub(L,'  if (!land || !road.id) return; GameObject *p = thing(photo)','  if (inn[1]) { bool out = false; for (const Ref& q : pool) if (GameObject* g = thing(q)) out |= g->active; land = inn[out]; return; }\n  if (!land || !road.id) return; GameObject *p = thing(photo)')
sub(L,'void land_frame() { // the night market:','void land_frame() { // the inn: the baths lie in front of the house, in its rooms and corridors one looks into its upper floor. The night market:')
# the inn is seen at night, whatever the clock says
sub(W,'/* the ride has one sky for all times of day: a lighter tone of its own clouds */ : C[life_time()]; }','/* the ride has one sky for all times of day: a lighter tone of its own clouds */ : C[at == 7 ? 3 : life_time()]; } // at the inn it is always night')
sub(W,'const bool night = life_time() >= 2; const Eye e = eye(at); static Dots D;','const bool night = at == 7 || life_time() >= 2; const Eye e = eye(at); static Dots D;')
s=open(P+L).read()
# find() is a lambda now shared: the old one is gone
assert s.count('auto find = [](Ref& r, const char* path)')==1
# land_frame is used before it is defined
print('land_frame declared in land.h:', 'void land_frame();' in open(P+H).read())
