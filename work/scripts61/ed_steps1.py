import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61'); from ed import F
h=F('moc3.h')
h.r("bool first; uint32_t rev;","bool first, later; /* later: the first points of its parts are worked out with moc3_rest, a few at a time */ uint32_t rev;")
h.r("Moc3Model* moc3_init(const Moc& m, void* mem, size_t size); void moc3_update(Moc3Model* m); void moc3_rest(Moc3Model* m); /* the points of the hidden parts, too */",
    "Moc3Model* moc3_init(const Moc& m, void* mem, size_t size); void moc3_update(Moc3Model* m); bool moc3_rest(Moc3Model* m, int points = 1 << 30); /* parts whose points are missing, until about so many are done; true: there are more */\nMoc3Model* moc3_begin(const Moc& m, void* mem); void moc3_seen(Moc3Model* m); /* the same as moc3_init in small steps: memory of the right size that is already cleared; then moc3_rest, or moc3_seen for the parts that can be seen */")
h.w()
c=F('moc3.cpp')
c.r("""Moc3Model* moc3_init(const Moc& m, void* mem, size_t size) {
  if (size < moc3_size(m)) return nullptr;
  memset(mem, 0, size); Moc3Model* r = (Moc3Model*)mem; lay(m, (uint8_t*)mem, *r); r->moc = m; r->first = true; const int32_t* c = m.c;""",
"""Moc3Model* moc3_init(const Moc& m, void* mem, size_t size) { if (size < moc3_size(m)) return nullptr; memset(mem, 0, size); Moc3Model* r = moc3_begin(m, mem); moc3_rest(r); return r; }
Moc3Model* moc3_begin(const Moc& m, void* mem) {
  Moc3Model* r = (Moc3Model*)mem; lay(m, (uint8_t*)mem, *r); r->moc = m; r->first = r->later = true; const int32_t* c = m.c;""")
c.r("void moc3_rest(Moc3Model* r) { for (int i = 0; i < r->moc.c[MC_MESH]; i++) if (r->late[i]) { Mix x; mix(*r, r->moc.s<int32_t>(S_MESH_KB)[i], x); mesh_points(*r, i, x); } }",
"static void points_of(Moc3Model* r, int i) { Mix x; mix(*r, r->moc.s<int32_t>(S_MESH_KB)[i], x); mesh_points(*r, i, x); }\nbool moc3_rest(Moc3Model* r, int points) { for (int i = 0; i < r->moc.c[MC_MESH]; i++) if (r->late[i]) { if (points <= 0) return true; points -= r->moc.s<int32_t>(S_MESH_VN)[i]; points_of(r, i); } return false; } void moc3_seen(Moc3Model* r) { for (int i = 0; i < r->moc.c[MC_MESH]; i++) if (r->late[i] && (r->dyn[i] & 1)) points_of(r, i); }")
c.r("bool first = r.first; r.first = false; if (!first) moc3_sort(mp, 600);","const bool first = r.first, later = r.later; r.first = r.later = false; if (!first) moc3_sort(mp, 600);")
c.r("if (re[i] || r.late[i]) { if (vis || r.keep[i] || first) {","if (re[i] || r.late[i]) { if (r.keep[i] || (!later && (vis || first))) {")
c.w()
