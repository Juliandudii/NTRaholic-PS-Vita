P='/home/user/ntraholic-vita-port/port/engine/'
def load(f):
    global s,name; name=f; s=open(P+f).read()
def save(): open(P+name,'w').write(s)
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(name,s.count(a),a[:160]); s=s.replace(a,b)
# ---- animations: a rig made ahead, or kept from the last time, only needs the present state of its objects
load('anim.cpp')
sub("std::vector<std::pair<uint32_t, int>> byPath; int names = -1, moves = -1;","std::vector<std::pair<uint32_t, int>> byPath; int names = -1, moves = -1, made = 0; /* how often it was made */")
sub("    names = g_names; moves = g_moves; nodes.assign(1, {root, nullptr, 0});","    made++; names = g_names; moves = g_moves; nodes.assign(1, {root, nullptr, 0});")
sub("  void open(Transform* root) { props.clear(); table.clear(); maps.clear(); tree = paths_of(root); }","  int treeNo = 0, parts = 0; void open(Transform* root) { props.clear(); table.clear(); maps.clear(); tree = paths_of(root); treeNo = tree->made; parts = g_parts; }\n  bool again(Transform* root) { // it was used or made before: true if everything is still in its place. Then only what the objects look like now is noted\n    if (!tree || maps.empty() || tree != paths_of(root) || tree->made != treeNo) return false; for (Prop& p : props) if (p.k && (!p.o || p.o->dead)) return false; for (Prop& p : props) { if (!p.k && parts != g_parts) if (Transform* t = at_path(p.path)) resolve(p, t); if (p.k) { p.defo = nullptr; get_now(p); } } parts = g_parts; return true; }")
sub("if (ready) return true; if (!ctl) return false; L(ctl); rig.open(go->tr);","if (ready) return true; if (!ctl) return false; L(ctl); if (!rig.again(go->tr)) rig.open(go->tr);")
sub("  int find_state(uint32_t h, int& l) {","  void make() { if (ready || !ctl || !go || !rig.maps.empty()) return; L(ctl); rig.open(go->tr); for (Clip* c : ctl->clips) if (c) rig.map(c); } // ahead of the first use\n  int find_state(uint32_t h, int& l) {")
sub("void anim_ahead() {","void anim_make(GameObject* g) { for (Comp* c : g->comps) if (c->cls == C_Animator && !c->dead) ((Anim*)c)->make(); } // the ties of a figure's animations: up to 1,500\nvoid anim_ahead() {")
save()
# ---- figures: names, more steps
load('live2d.cpp')
sub("static Obj* named_in(Obj* list, Obj* id) { if (!list || !id) return nullptr; std::string n = str_to_utf8(id); Arr* a = (Arr*)list; Obj** e = (Obj**)a->data; for (uint32_t i = 0; i < a->len; i++) if (N<Comp>(e[i])->go->name == n) return e[i]; return nullptr; }",
'''static Obj* named_in(Obj* list, Obj* id) { // a figure looks for a hundred of its parameters in the picture in which it appears: from the second one on by their names' numbers
  if (!list || !id) return nullptr; std::string n = str_to_utf8(id); Arr* a = (Arr*)list; Obj** e = (Obj**)a->data; static Obj* of; static int at = -1; static std::vector<std::pair<uint32_t, uint32_t>> by; auto key = [](const std::string& s) { uint32_t h = 2166136261u; for (char c : s) h = (h ^ (uint8_t)c) * 16777619u; return h; }; if (of != list || at != g_frame) { of = list; at = g_frame; by.clear(); for (uint32_t i = 0; i < a->len; i++) by.push_back({key(N<Comp>(e[i])->go->name), i}); std::sort(by.begin(), by.end()); }
  for (auto f = std::lower_bound(by.begin(), by.end(), std::make_pair(key(n), 0u)); f != by.end() && f->first == key(n); ++f) if (f->second < a->len && N<Comp>(e[f->second])->go->name == n) return e[f->second]; for (uint32_t i = 0; i < a->len; i++) if (N<Comp>(e[i])->go->name == n) return e[i]; return nullptr; }''')
sub("struct Ready { intptr_t moc; Moc3Model* m; int step; };","struct Ready { intptr_t moc; Moc3Model* m; int step, id; };")
sub("void l2d_gl_make(Moc3Model* m, int step);","void l2d_gl_make(Moc3Model* m, int step); void anim_make(GameObject* g);",1)
sub("for (Ready& r : ready) if (r.step < 3) { l2d_gl_make(r.m, r.step++); return true; } else if (r.step < 9) { if (!moc3_sort(r.m, 4000)) r.step = 9; return true; }","for (Ready& r : ready) if (r.step < 4) { l2d_gl_make(r.m, r.step++); return true; } else if (r.step == 4) { if (!moc3_sort(r.m, 3000)) r.step++; return true; } else if (r.step == 5) { r.step++; UObj* o = by_id(r.id); if (o && !o->dead && ((Comp*)o)->go) anim_make(((Comp*)o)->go); return true; }")
sub("ready.push_back({(intptr_t)a->data, moc3_init(q, mem, n), 0});","ready.push_back({(intptr_t)a->data, moc3_init(q, mem, n), 0, id});")
save()
# ---- drawing
load('live2d.h')
sub("mutable std::vector<uint16_t> all; /* every triangle of the figure, as the graphics chip gets them */ };","mutable std::vector<uint16_t> all; mutable std::vector<int32_t> at; /* every triangle of the figure as the graphics chip gets them, in the order of drawing when they were put together; at: where each part begins */ };")
sub("where its remaining corners and points lie behind the figure's own ones","how many corners are left, where its points lie behind the figure's own ones")
sub("struct FigCut { int mesh, n, first, count, v0;","struct FigCut { int mesh, n, count, v0;")
save()
load('render.cpp')
i=s.index("static const std::vector<uint16_t>& l2d_list(const Moc3Model& m, const FigCuts& cuts) {"); j=s.index("static void cut_need(L2DView* v, int i) {",i)
s=s[:i]+'''static const std::vector<uint16_t>& l2d_list(const Moc3Model& m, const FigCuts& cuts) { // all triangles of a figure, of its divided parts the squares that are left. The parts stand in the order of drawing, so that many neighbours can be drawn together before the figure has a list of its own
  std::vector<uint16_t>& ix = cuts.all; if (!ix.empty()) return ix; const int M = m.moc.c[MC_MESH]; const int32_t *in = m.moc.s<int32_t>(46); std::vector<int> ord((size_t)M); for (int i = 0; i < M; i++) ord[(size_t)i] = i; std::stable_sort(ord.begin(), ord.end(), [&](int a, int b) { return m.renderOrder[a] < m.renderOrder[b]; }); cuts.at.assign((size_t)M, 0); ix.reserve((size_t)(m.moc.c[MC_IDX] + cuts.corners));
  for (int i : ord) { const int cut = cuts.of[(size_t)i]; const size_t first = ix.size(); cuts.at[(size_t)i] = (int32_t)first; if (cut < 0) { const uint16_t *p = m.idxPtr[i], v0 = (uint16_t)m.vbase[i]; ix.resize(first + (size_t)in[i]); for (int k = 0; k < in[i]; k++) ix[first + (size_t)k] = (uint16_t)(v0 + p[k]); continue; }
    const FigCut& c = cuts.list[(size_t)cut]; const int w = c.n + 1; std::vector<uint16_t> at((size_t)(w * w)); for (size_t k = 0; k < c.at.size(); k++) at[c.at[k]] = (uint16_t)(c.v0 + (int)k); const uint32_t* bit = l2d_squares(l2d_key(m.moc), c.mesh); for (int j = 0; j < c.n; j++) for (int e = 0; e < c.n; e++) if (bit[(j * c.n + e) >> 5] >> ((j * c.n + e) & 31) & 1) { size_t p = (size_t)(j * w + e); for (size_t q : {p, p + 1, p + 1 + (size_t)w, p, p + 1 + (size_t)w, p + (size_t)w}) ix.push_back(at[q]); } }
  return ix; }
'''+s[j:]
sub("static void part_list(const L2DView* v, int i, size_t& at, size_t& n) { const Moc& m = v->m->moc; const int cut = v->cuts->of[(size_t)i]; if (cut < 0) { at = (size_t)m.s<int32_t>(45)[i]; n = (size_t)m.s<int32_t>(46)[i]; } else { at = (size_t)v->cuts->list[(size_t)cut].first; n = (size_t)v->cuts->list[(size_t)cut].count; } }","static void part_list(const L2DView* v, int i, size_t& at, size_t& n) { const int cut = v->cuts->of[(size_t)i]; if (v->cuts->all.empty()) l2d_list(*v->m, *v->cuts); at = (size_t)v->cuts->at[(size_t)i]; n = (size_t)(cut < 0 ? v->m->moc.s<int32_t>(46)[i] : v->cuts->list[(size_t)cut].count); }")
sub("uint32_t first = (uint32_t)i0[i]; int count = in[i]; if (cut >= 0) { const FigCut& k = v->cuts->list[(size_t)cut]; if (!k.count) continue; first = (uint32_t)k.first; count = k.count; cut_need(v, i); }","if (cut >= 0) { if (!v->cuts->list[(size_t)cut].count) continue; cut_need(v, i); } size_t first, count; part_list(v, i, first, count);")
sub("figParts.push_back({i, first, (uint32_t)count, {at[0], at[1], at[2], at[3]}});","figParts.push_back({i, (uint32_t)first, (uint32_t)count, {at[0], at[1], at[2], at[3]}});")
sub(", *in = m.moc.s<int32_t>(46), *i0 = m.moc.s<int32_t>(45);\n#ifndef __vita__\n  if (g_l2dRow >= 0)",", *in = m.moc.s<int32_t>(46);\n#ifndef __vita__\n  if (g_l2dRow >= 0)")
sub("const int32_t *vn = m.moc.s<int32_t>(43), *in = m.moc.s<int32_t>(46), *i0 = m.moc.s<int32_t>(45), *ti = m.moc.s<int32_t>(41); const int ch =","const int32_t *vn = m.moc.s<int32_t>(43), *in = m.moc.s<int32_t>(46), *ti = m.moc.s<int32_t>(41); const int ch =")
sub("const int cut = v->cuts->of[(size_t)d]; int first = i0[d], count = in[d]; float box[4]; if (cut >= 0) { const FigCut& c = v->cuts->list[(size_t)cut]; if (!c.count) continue; first = c.first; count = c.count; cut_box(m, c, box); }","const int cut = v->cuts->of[(size_t)d]; size_t first, count_; part_list(v, d, first, count_); const int count = (int)count_; float box[4]; if (cut >= 0) { const FigCut& c = v->cuts->list[(size_t)cut]; if (!c.count) continue; cut_box(m, c, box); }")
# how finely the pictures are used: both halves ahead
sub("namespace { struct Arrays { Moc3Model* m; GLuint b[3]; std::vector<double> a; }; }","namespace { struct Arrays { Moc3Model* m; GLuint b[3]; std::vector<double> a, shown; }; }")
sub("static const Arrays* kept_of(const Moc3Model* m);","static std::vector<double> l2d_shown(Moc3Model& m) { moc3_rest(&m); const std::vector<int> d = tri_steps(m); const int32_t *ti = m.moc.s<int32_t>(41), *in = m.moc.s<int32_t>(46); std::vector<double> b(d.size()); for (int i = 0; i < m.moc.c[MC_MESH]; i++) if (ti[i] >= 0) { double& s = b[(size_t)ti[i]]; for (int k = 0; k + 2 < in[i]; k += d[(size_t)ti[i]]) s += tri_area(m.posPtr[i], m.idxPtr[i] + k); } return b; } // and how large they are in its present pose\nstatic const Arrays* kept_of(const Moc3Model* m);")
i=s.index("  if (v->fine.size() != v->tex.size()) { Moc3Model& m = *v->m; moc3_rest(&m);"); j=s.index("    v->fine.assign(v->tex.size(), 0);",i)
s=s[:i]+'''  if (v->fine.size() != v->tex.size()) { Moc3Model& m = *v->m; const Arrays* r = kept_of(&m); std::vector<double> a = r && !r->a.empty() ? r->a : l2d_areas(m), b = r && !r->shown.empty() ? r->shown : l2d_shown(m); a.resize(v->tex.size()); b.resize(v->tex.size());
'''+s[j:]
sub("void l2d_gl_make(Moc3Model* m, int step) { // three steps, one per picture","void l2d_gl_make(Moc3Model* m, int step) { // four steps, one per picture")
sub("keep({m, {0, 0, 0}, {}}); a = &kept.back(); }","keep({m, {0, 0, 0}, {}, {}}); a = &kept.back(); }")
sub("else a->a = l2d_areas(*m); }","else if (step == 2) a->a = l2d_areas(*m); else a->shown = l2d_shown(*m); }")
save()
