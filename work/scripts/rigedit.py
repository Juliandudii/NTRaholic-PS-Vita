P='/home/user/ntraholic-vita-port/port/'
s=open(P+'engine/anim.cpp').read()
def rep(a,b):
    global s
    if s.count(a)!=1: raise SystemExit('not once: %d %s'%(s.count(a),a[:80]))
    s=s.replace(a,b)
rep('  std::unordered_map<uint32_t, Transform*> paths; std::vector<Prop> props;','  struct Node { Transform *t, *up; uint32_t path; }; std::vector<Node> nodes; std::vector<std::pair<uint32_t, int>> byPath; int names = -1; std::vector<Prop> props;')
i=s.index('  void walk(Transform* t, uint32_t h, bool top) { for (Transform* k : t->kids)'); j=s.index('  const std::vector<int>& map(Clip* c) {',i)
s=s[:i]+'''  void walk(Transform* t, uint32_t h, bool top) { for (Transform* k : t->kids) { uint32_t c = top ? crc(k->go->name.c_str()) : crc_more(crc_more(h, "/"), k->go->name.c_str()); nodes.push_back({k, t, c}); walk(k, c, false); } }
  bool same(Transform* t, size_t& i) { for (Transform* k : t->kids) { if (i >= nodes.size() || nodes[i].t != k || nodes[i].up != t) return false; i++; if (!same(k, i)) return false; } return true; }
  void open(Transform* root) { props.clear(); maps.clear(); size_t i = 1; if (names == g_names && !nodes.empty() && nodes[0].t == root && same(root, i) && i == nodes.size()) return; // switched on again, and nothing below it was moved or renamed
    names = g_names; nodes.assign(1, {root, nullptr, 0}); walk(root, 0, true); byPath.clear(); for (size_t k = 0; k < nodes.size(); k++) byPath.push_back({nodes[k].path, (int)k}); std::sort(byPath.begin(), byPath.end()); }
  Transform* at_path(uint32_t p) { auto e = std::lower_bound(byPath.begin(), byPath.end(), std::make_pair(p, 0)); return e != byPath.end() && e->first == p ? nodes[e->second].t : nullptr; }
'''+s[j:]
rep('auto t = paths.find(b.path); if (t != paths.end()) resolve(p, t->second);','if (Transform* t = at_path(b.path)) resolve(p, t);')
rep('for (auto i = paths.begin(); i != paths.end();) if (i->second->dead) i = paths.erase(i); else ++i;','for (Node& n : nodes) if (n.t && n.t->dead) n.t = nullptr;')
open(P+'engine/anim.cpp','w').write(s)
s=open(P+'engine/objects.cpp').read()
rep('{ c->go->name = str_to_utf8(n); go_named(c->go); }','{ g_names++; c->go->name = str_to_utf8(n); go_named(c->go); }')
rep('else if (std::string* s = x->nm()) { *s = str_to_utf8(n);','else if (std::string* s = x->nm()) { g_names++; *s = str_to_utf8(n);')
rep('void go_named(GameObject* g) {','int g_names; void go_named(GameObject* g) {')
open(P+'engine/objects.cpp','w').write(s)
s=open(P+'engine/engine.h').read()
rep('extern int g_frame;','extern int g_frame, g_names; /* counts the changes of names */')
open(P+'engine/engine.h','w').write(s)
print('ok')
