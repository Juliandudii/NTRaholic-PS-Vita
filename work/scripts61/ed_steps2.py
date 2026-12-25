import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61'); from ed import F
h=F('live2d.h')
h.r("mutable std::vector<uint16_t> all; mutable std::vector<int32_t> at; /* every triangle of the figure as the graphics chip gets them, in the order of drawing when they were put together; at: where each part begins */ };",
    "mutable std::vector<uint16_t> all; mutable std::vector<int32_t> at; mutable std::vector<int> ord; mutable int done = 0; /* every triangle of the figure as the graphics chip gets them, in the order of drawing when they were put together; at: where each part begins; ord, done: while that is going on, the order and how many parts are in */ };")
h.w()
r=F('render.cpp')
r.r("namespace { struct Arrays { Moc3Model* m; GLuint b[3]; std::vector<double> a, shown; }; }",
    "namespace { struct Arrays { Moc3Model* m; GLuint b[3]; int points = 0; size_t corners = 0; std::vector<double> a, shown; int sums = 0, sizes = 0; }; } /* points, sums, sizes: how many of its parts are done, corners: how many of its corners */")
r.r("""static std::vector<double> l2d_areas(const Moc3Model& m) { const std::vector<int> d = tri_steps(m); const int32_t *ti = m.moc.s<int32_t>(41), *in = m.moc.s<int32_t>(46); std::vector<double> a(d.size()); for (int i = 0; i < m.moc.c[MC_MESH]; i++) if (ti[i] >= 0) { double& s = a[(size_t)ti[i]]; for (int k = 0; k + 2 < in[i]; k += d[(size_t)ti[i]]) s += tri_area(m.uvPtr[i], m.idxPtr[i] + k); } return a; } // by picture: how much of it all its triangles cover
static std::vector<double> l2d_shown(Moc3Model& m) { moc3_rest(&m); const std::vector<int> d = tri_steps(m); const int32_t *ti = m.moc.s<int32_t>(41), *in = m.moc.s<int32_t>(46); std::vector<double> b(d.size()); for (int i = 0; i < m.moc.c[MC_MESH]; i++) if (ti[i] >= 0) { double& s = b[(size_t)ti[i]]; for (int k = 0; k + 2 < in[i]; k += d[(size_t)ti[i]]) s += tri_area(m.posPtr[i], m.idxPtr[i] + k); } return b; } // and how large they are in its present pose
""",
"""template <class P> static void l2d_sums(const Moc3Model& m, P at, std::vector<double>& a, int& part, int tris = 1 << 30) { // by picture: how much of it all its triangles cover (at: places in the picture), or how large they are in its present pose (its points). part: the next one that is to be added, for a few at a time
  const std::vector<int> d = tri_steps(m); if (!part) a.assign(d.size(), 0); const int32_t *ti = m.moc.s<int32_t>(41), *in = m.moc.s<int32_t>(46); for (; part < m.moc.c[MC_MESH] && tris > 0; part++) if (ti[part] >= 0) { double& s = a[(size_t)ti[part]]; const int step = d[(size_t)ti[part]]; for (int k = 0; k + 2 < in[part]; k += step) s += tri_area(at[part], m.idxPtr[part] + k); tris -= in[part] / step; } }
""")
r.r("const Arrays* r = kept_of(&m); std::vector<double> a = r && !r->a.empty() ? r->a : l2d_areas(m), b = r && !r->shown.empty() ? r->shown : l2d_shown(m); a.resize(v->tex.size());",
    "const Arrays* r = kept_of(&m); std::vector<double> a, b; int k = 0; if (r && r->sums) a = r->a, k = r->sums; l2d_sums(m, m.uvPtr, a, k); if (r && r->sizes == m.moc.c[MC_MESH]) b = r->shown; else { moc3_rest(&m); k = 0; l2d_sums(m, m.posPtr, b, k); } a.resize(v->tex.size());")
r.r("""static const std::vector<uint16_t>& l2d_list(const Moc3Model& m, const FigCuts& cuts) { // all triangles of a figure, of its divided parts the squares that are left. The parts stand in the order of drawing, so that many neighbours can be drawn together before the figure has a list of its own
  std::vector<uint16_t>& ix = cuts.all; if (!ix.empty()) return ix; const int M = m.moc.c[MC_MESH]; const int32_t *in = m.moc.s<int32_t>(46); std::vector<int> ord((size_t)M); for (int i = 0; i < M; i++) ord[(size_t)i] = i; std::stable_sort(ord.begin(), ord.end(), [&](int a, int b) { return m.renderOrder[a] < m.renderOrder[b]; }); cuts.at.assign((size_t)M, 0); ix.reserve((size_t)(m.moc.c[MC_IDX] + cuts.corners));
  for (int i : ord) { const int cut = cuts.of[(size_t)i];""",
"""static const std::vector<uint16_t>& l2d_list(const Moc3Model& m, const FigCuts& cuts, size_t more = ~(size_t)0 >> 1) { // all triangles of a figure, of its divided parts the squares that are left. The parts stand in the order of drawing, so that many neighbours can be drawn together before the figure has a list of its own. more: about so many corners at a time
  std::vector<uint16_t>& ix = cuts.all; const int M = m.moc.c[MC_MESH]; if (cuts.done >= M) return ix; const int32_t *in = m.moc.s<int32_t>(46); std::vector<int>& ord = cuts.ord; if (!cuts.done) { ord.resize((size_t)M); for (int i = 0; i < M; i++) ord[(size_t)i] = i; std::stable_sort(ord.begin(), ord.end(), [&](int a, int b) { return m.renderOrder[a] < m.renderOrder[b]; }); cuts.at.assign((size_t)M, 0); ix.reserve((size_t)(m.moc.c[MC_IDX] + cuts.corners)); }
  for (const size_t end = ix.size() + more; cuts.done < M && ix.size() < end;) { const int i = ord[(size_t)cuts.done++], cut = cuts.of[(size_t)i];""")
r.r("ix.push_back(at[q]); } }\n  return ix; }","ix.push_back(at[q]); } }\n  if (cuts.done >= M) ord = {}; return ix; }")
r.r("if (v->cuts->all.empty()) l2d_list(*v->m, *v->cuts); at =","l2d_list(*v->m, *v->cuts); at =")
r.r("""static void l2d_points(const Moc3Model& m, GLuint& b) { const FigCuts& cuts = l2d_cuts(m.moc); int nv = m.moc.c[MC_UV] / 2 + cuts.points; const int32_t* vn = m.moc.s<int32_t>(43); std::unique_ptr<MV2[]> uv(new MV2[(size_t)nv]); for (const FigCut& c : cuts.list) cut_grid(c, m.uvPtr[c.mesh], true, &uv[(size_t)c.v0]); for (int i = 0; i < m.moc.c[MC_MESH]; i++) { MV2* q = &uv[(size_t)m.vbase[i]]; const MV2* p = m.uvPtr[i]; for (int k = 0; k < vn[i]; k++) q[k] = {p[k].x, 1 - p[k].y}; } glGenBuffers(1, &b); glBindBuffer(GL_ARRAY_BUFFER, b); glBufferData(GL_ARRAY_BUFFER, nv * 8, uv.get(), GL_STATIC_DRAW); on.arr = -1; }
static void l2d_corners(const Moc3Model& m, GLuint& b) { const std::vector<uint16_t>& ix = l2d_list(m, l2d_cuts(m.moc)); glGenBuffers(1, &b); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b); glBufferData(GL_ELEMENT_ARRAY_BUFFER, ix.size() * 2, ix.data(), GL_STATIC_DRAW); on.arr = -1; on.ix = ~0u; }
void l2d_gl_make(Moc3Model* m, int step) { // four steps, one per picture
  if (g_noDraw) return; Arrays* a = (Arrays*)kept_of(m); if (!a) { if (step) return; keep({m, {0, 0, 0}, {}, {}}); a = &kept.back(); } if (step == 0) l2d_points(*m, a->b[1]); else if (step == 1) l2d_corners(*m, a->b[2]); else if (step == 2) a->a = l2d_areas(*m); else a->shown = l2d_shown(*m); }
""",
"""static bool l2d_points(const Moc3Model& m, GLuint& b, int& part, int more = 1 << 30) { // where its points lie in the pictures: of the next parts, and then of the divided ones, about so many at a time. True: there are more
  const FigCuts& cuts = l2d_cuts(m.moc); const int M = m.moc.c[MC_MESH], all = M + (int)cuts.list.size(); const int32_t* vn = m.moc.s<int32_t>(43); if (part >= all) return false; if (!b) glGenBuffers(1, &b); glBindBuffer(GL_ARRAY_BUFFER, b); on.arr = -1; if (!part) glBufferData(GL_ARRAY_BUFFER, (m.moc.c[MC_UV] / 2 + cuts.points) * 8, nullptr, GL_STATIC_DRAW);
  static std::vector<MV2, Raw<MV2>> uv; for (const int end = part < M ? M : all; part < end && more > 0;) { const int from = part < M ? m.vbase[part] : cuts.list[(size_t)(part - M)].v0; size_t n = 0; for (; part < end && n < 2000; part++) { const FigCut* c = part < M ? nullptr : &cuts.list[(size_t)(part - M)]; const size_t k = c ? c->at.size() : (size_t)vn[part]; if (uv.size() < n + k) uv.resize(n + k + 1000); MV2* q = &uv[n]; if (c) cut_grid(*c, m.uvPtr[c->mesh], true, q); else { const MV2* p = m.uvPtr[part]; for (size_t e = 0; e < k; e++) q[e] = {p[e].x, 1 - p[e].y}; } n += k; } glBufferSubData(GL_ARRAY_BUFFER, from * 8, (GLsizeiptr)(n * 8), uv.data()); more -= (int)n; } return part < all; }
static bool l2d_corners(const Moc3Model& m, GLuint& b, size_t& sent, size_t more = ~(size_t)0 >> 1) { // and its triangles
  const FigCuts& cuts = l2d_cuts(m.moc); const std::vector<uint16_t>& ix = l2d_list(m, cuts, more); const int M = m.moc.c[MC_MESH]; if (!b) glGenBuffers(1, &b); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b); on.arr = -1; on.ix = ~0u; if (!sent) { size_t n = 0; for (int i = 0; i < M; i++) n += (size_t)(cuts.of[(size_t)i] < 0 ? m.moc.s<int32_t>(46)[i] : cuts.list[(size_t)cuts.of[(size_t)i]].count); glBufferData(GL_ELEMENT_ARRAY_BUFFER, (GLsizeiptr)(n * 2), nullptr, GL_STATIC_DRAW); }
  const size_t n = std::min(ix.size() - sent, more * 2); if (n) glBufferSubData(GL_ELEMENT_ARRAY_BUFFER, (GLintptr)(sent * 2), (GLsizeiptr)(n * 2), &ix[sent]); sent += n; return cuts.done < M || sent < ix.size(); }
bool l2d_gl_make(Moc3Model* m) { // for a figure that hasn't appeared yet, a little with every picture. True: there is more to do
  if (g_noDraw) return false; Arrays* a = (Arrays*)kept_of(m); if (!a) { keep({m, {0, 0, 0}}); a = &kept.back(); } const int M = m->moc.c[MC_MESH]; if (l2d_points(*m, a->b[1], a->points, 5000)) return true; if (!a->filled) { a->filled = !l2d_corners(*m, a->b[2], a->corners, 12000); return true; }
  if (a->sums < M) { l2d_sums(*m, m->uvPtr, a->a, a->sums, 2000); return true; } if (moc3_rest(m, 1500)) return true; if (a->sizes < M) l2d_sums(*m, m->posPtr, a->shown, a->sizes, 2000); return a->sizes < M; }
""")
r.r("int points = 0; size_t corners = 0; std::vector<double> a, shown;","int points = 0; size_t corners = 0; bool filled = false; std::vector<double> a, shown;")
r.r("corners: how many of its corners */","corners: how many of its corners, and whether that is all */")
r.r("{ Arrays a{v->m, {v->vb, v->ub, v->ib}, {}}; if (v->m) keep(a);","{ Arrays a{v->m, {v->vb, v->ub, v->ib}, 1 << 30, 0, true}; if (v->m) keep(a);")
r.r("if (!v->vb) { GLuint b[3] = {0, 0, 0}; for (size_t i = 0; i < kept.size(); i++) if (kept[i].m == v->m) { memcpy(b, kept[i].b, sizeof b); kept.erase(kept.begin() + (long)i); break; } if (!b[0]) glGenBuffers(1, &b[0]); if (!b[1]) l2d_points(m, b[1]); if (!b[2]) l2d_corners(m, b[2]); v->vb = b[0]; v->ub = b[1]; v->ib = b[2]; v->sent = -1; }",
    "if (!v->vb) { Arrays a{v->m, {0, 0, 0}}; for (size_t i = 0; i < kept.size(); i++) if (kept[i].m == v->m) { a = std::move(kept[i]); kept.erase(kept.begin() + (long)i); break; } if (!a.b[0]) glGenBuffers(1, &a.b[0]); l2d_points(m, a.b[1], a.points); if (!a.filled) l2d_corners(m, a.b[2], a.corners); v->vb = a.b[0]; v->ub = a.b[1]; v->ib = a.b[2]; v->sent = -1; }")
r.w()
l=F('live2d.cpp')
l.r("struct Ready { intptr_t moc; Moc3Model* m; int step, id; };","struct Ready { intptr_t moc; Moc3Model* m; int step, id; size_t size, clear; };")
l.r("void l2d_gl_make(Moc3Model* m, int step);","bool l2d_gl_make(Moc3Model* m);")
l.r("""  for (Ready& r : ready) if (r.step < 4) { l2d_gl_make(r.m, r.step++); return true; } else if (r.step == 4) { if (!moc3_sort(r.m, 3000)) r.step++; return true; } else if (r.step == 5) { r.step++; UObj* o = by_id(r.id); if (o && !o->dead && ((Comp*)o)->go) anim_make(((Comp*)o)->go); return true; }
""","""  for (Ready& r : ready) switch (r.step) {
    case 0: if (r.clear < r.size) { const size_t n = std::min<size_t>(r.size - r.clear, 128 << 10); memset((char*)r.m + r.clear, 0, n); r.clear += n; } else { moc3_begin(view(r.moc), r.m); r.step++; } return true;
    case 1: if (!moc3_rest(r.m, 1500)) r.step++; return true;
    case 2: if (!l2d_gl_make(r.m)) r.step++; return true;
    case 3: if (!moc3_sort(r.m, 2000)) r.step++; return true;
    case 4: { r.step++; UObj* o = by_id(r.id); if (o && !o->dead && ((Comp*)o)->go) anim_make(((Comp*)o)->go); return true; } }
""")
l.r("ready.push_back({(intptr_t)a->data, moc3_init(q, mem, n), 0, id}); return true; } return false; }",
    "ready.push_back({(intptr_t)a->data, (Moc3Model*)mem, 0, id, n, 0}); return true; } return false; }\nstatic void finish(Ready& r) { if (!r.step) { memset((char*)r.m + r.clear, 0, r.size - r.clear); moc3_begin(view(r.moc), r.m); } moc3_seen(r.m); } // it appears before it is quite ready")
l.r("if (ready[i].m == (Moc3Model*)mem) { ready.erase(ready.begin() + (long)i); return mem; }","if (ready[i].m == (Moc3Model*)mem) { finish(ready[i]); ready.erase(ready.begin() + (long)i); return mem; }")
l.r("So all figures of a place are made ready after it was loaded, one step per picture,","So all figures of a place are made ready after it was loaded, a small step with every picture,")
l.w()
t=F('/home/user/ntraholic-vita-port/port/host/moc_twin.cpp')
t.r("#define moc3_init OWN(init)\n","#define moc3_init OWN(init)\n#define moc3_begin OWN(begin)\n#define moc3_seen OWN(seen)\n"); t.w()
