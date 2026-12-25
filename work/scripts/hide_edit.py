exec(open('/tmp/claude-0/s/686048721286/scratchpad/rep.py').read())
P='/home/user/ntraholic-vita-port/port/'
# --- shaders: a figure's part in full opacity
edit(P+'engine/shaders.h',[
('P_GRADE, P_L2D, P_L2DM, P_MASK, P_N };','P_GRADE, P_L2D, P_L2DM, P_MASK, P_L2DC, P_N };'),
('VS2D, VS2D, VSL2D, VSL2D, VSL2D};','VS2D, VS2D, VSL2D, VSL2D, VSL2D, VSL2D};'),
('OUT(ch * (tex2D(s, v).a * i.x * i.y));"),\n','OUT(ch * (tex2D(s, v).a * i.x * i.y));"),\n  /* P_L2DC: in full opacity */ FSL("", "OUT(tex2D(s, v));"),\n'),
])
# --- pictures without any transparent part; pictures behind others
edit(P+'engine/tex.cpp',[
('bool tex_alpha(Texture* t) {','bool pack_solid(int s) { return s >= 0 && (size_t)s < nGame && (ent[s].z & 128); } /* nothing in it is transparent */ bool tex_alpha(Texture* t) {'),
('void tex_need(Texture* t) { if (!t || t->gl || t->rt || t->dyn) return;','void tex_behind(Texture* t) { if (!t || t->rt || t->dyn) return; L(t); if (t->gl) t->used = t->shown = (uint32_t)g_frame; else if (t->slot >= 0) ask(t->slot, false); } // hidden behind something now: it stays, or comes in without haste\nvoid tex_need(Texture* t) { if (!t || t->gl || t->rt || t->dyn) return;'),
])
edit(P+'engine/gfx.h',[('float pack_rate(int slot); bool tex_alpha(Texture* t);','float pack_rate(int slot); bool pack_solid(int slot); void tex_behind(Texture* t); bool tex_alpha(Texture* t);')])
# --- figures: parts that can hide everything
edit(P+'engine/live2d.h',[('std::vector<int> setOf; uint32_t vb = 0,','std::vector<int> setOf; struct Full { int mesh; std::vector<uint16_t> edge; }; std::vector<Full> full; /* parts without transparent pixels that are large enough to hide everything below, with their borders */ uint32_t vb = 0,')])
edit(P+'engine/live2d.cpp',[
('std::vector<L2DView*> g_l2d; void l2d_gl_free(L2DView* v);','''std::vector<L2DView*> g_l2d; void l2d_gl_free(L2DView* v);
#include "solid.h"
uint32_t l2d_key(const Moc& m) { uint32_t h = 2166136261u; auto add = [&](const int32_t* p, int n) { for (int i = 0; i < n; i++) h = (h ^ (uint32_t)p[i]) * 16777619u; }; add(m.c, 20); add(m.s<int32_t>(43), m.c[MC_MESH]); add(m.s<int32_t>(46), m.c[MC_MESH]); return h; } // names a figure by the numbers of its points
std::vector<uint16_t> l2d_border(const Moc3Model& m, int i) { std::vector<std::pair<uint16_t, uint16_t>> e; const uint16_t* x = m.idxPtr[i]; int n = m.moc.s<int32_t>(46)[i]; for (int k = 0; k + 2 < n; k += 3) for (int q = 0; q < 3; q++) { uint16_t a = x[k + q], b = x[k + (q + 1) % 3]; e.push_back({std::min(a, b), std::max(a, b)}); } std::sort(e.begin(), e.end()); std::vector<uint16_t> o; for (size_t k = 0, j; k < e.size(); k = j) { for (j = k + 1; j < e.size() && e[j] == e[k]; j++) {} if (j - k == 1) { o.push_back(e[k].first); o.push_back(e[k].second); } } return o; } // the sides that belong to one triangle only'''),
('sets.clear(); setOf.assign(q->moc.c[MC_MESH], -1);','full.clear(); uint32_t key = l2d_key(q->moc); for (auto& s : solidParts) if (s.key == key && s.mesh < q->moc.c[MC_MESH]) full.push_back({s.mesh, l2d_border(*q, s.mesh)}); sets.clear(); setOf.assign(q->moc.c[MC_MESH], -1);'),
])
open(P+'engine/solid.h','w').write('// Made by port/art/make_solid.py: parts of the figures that are not transparent anywhere and fill the whole picture at some time.\n#pragma once\nstatic const struct { uint32_t key; int mesh; } solidParts[] = {{0, 0}};\n')
s=open(P+'engine/render.cpp').read()
def rep(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit('count %d: %s'%(s.count(a),a[:90]))
    s=s.replace(a,b)
rep('struct Cmd { uint8_t kind = K_DRAW; bool inv = false; St st; uint32_t first = 0, count = 0, base = 0;','struct Cmd { uint8_t kind = K_DRAW; bool inv = false; St st; uint32_t first = 0, count = 0, base = 0, v0 = 0, v1 = 0; /* v0 to v1: its points */')
rep('c->st = s; c->base = curBase; c->first = (uint32_t)ib.size(); } c->count += ni;','c->st = s; c->base = curBase; c->first = (uint32_t)ib.size(); c->v0 = (uint32_t)at; } c->count += ni; c->v1 = (uint32_t)(at + nv);')
rep('static void quad(const St& s, const Vtx* q) {','''// what is hidden: a picture without any transparent part over the whole screen makes everything drawn before it useless
static std::vector<Pass> ps; static Pass uip; static int snap; // uip: the port's own menus, drawn last; snap: the game's picture without them, 1 wanted, 2 kept
Texture* white_tex(); static bool opaque(Texture* t) { return t && !t->rt && !t->dyn && (t == white_tex() || pack_solid(t->slot)); }
static bool plain_state(const St& s) { return s.prog == P_TEX && s.src == 1 && s.dst == 10 && !s.op && !s.sten && !s.clip && s.cmask == 15; }
static bool fills(const Vtx* q) { // four corners of an upright rectangle around the whole picture
  float x0 = std::min({q[0].x, q[1].x, q[2].x, q[3].x}), x1 = std::max({q[0].x, q[1].x, q[2].x, q[3].x}), y0 = std::min({q[0].y, q[1].y, q[2].y, q[3].y}), y1 = std::max({q[0].y, q[1].y, q[2].y, q[3].y}); if (x0 > -.9996f || x1 < .9996f || y0 > -.9996f || y1 < .9996f) return false; int seen = 0;
  for (int i = 0; i < 4; i++) { bool r = fabsf(q[i].x - x1) < 1e-4f, u = fabsf(q[i].y - y1) < 1e-4f; if ((!r && fabsf(q[i].x - x0) > 1e-4f) || (!u && fabsf(q[i].y - y0) > 1e-4f) || q[i].c >> 24 != 255 || q[i].u < -.001f || q[i].u > 1.001f || q[i].v < -.001f || q[i].v > 1.001f) return false; seen |= 1 << (r + 2 * u); } return seen == 15; }
static void drop_below() { if (cur != &ps[0] || ps.size() > 1) return; for (Cmd& c : cur->cmds) if (c.st.tex && c.st.tex->rt) ((RenderTex*)c.st.tex)->wanted = false; cur->cmds.clear(); cur->clears.assign(1, {0, {0, 0, 0, 1}}); cur->grab = cur->grade = false; cur->lastGrab = 0; masks.clear(); vb.resize(12); ib.resize(18); curBase = 0; }
static void quad(const St& s, const Vtx* q) {''')
rep('void parts_update(float dt);\nstatic std::vector<Pass> ps; static Pass uip; static int snap; // uip: the port\'s own menus, drawn last; snap: the game\'s picture without them, 1 wanted, 2 kept\n','void parts_update(float dt);\n')
# sprites
rep('draw_poly(s, m, sp->pos.data(), sp->uv.data(), sp->pos.size(), sp->idx.data(), sp->idx.size(), rgba(t), fx, fy); if (r->maskInt) sprite_mask(v, false); }','''if (cur == &ps[0] && sprite_fills(sp, m, fx, fy, s, rgba(t))) drop_below(); draw_poly(s, m, sp->pos.data(), sp->uv.data(), sp->pos.size(), sp->idx.data(), sp->idx.size(), rgba(t), fx, fy); if (r->maskInt) sprite_mask(v, false); }''')
rep('static void draw_sprite(SpriteRenderer* r, const View& v) {','''static bool sprite_fills(Sprite* sp, const M2& m, float fx, float fy, const St& s, uint32_t col) { if (sp->pos.size() != 4 || sp->idx.size() != 6 || col >> 24 != 255 || !plain_state(s) || !opaque(s.tex)) return false; Vtx q[4]; for (int i = 0; i < 4; i++) { m.at(sp->pos[i].x * fx, sp->pos[i].y * fy, 0, q[i].x, q[i].y); q[i].u = sp->uv[i].x; q[i].v = sp->uv[i].y; q[i].c = col; } return fills(q); }
static bool sprite_hides(SpriteRenderer* r, const View& v) { Sprite* sp = L(r->sprite); if (!sp || r->maskInt || r->color.w < .998f || sp->pos.size() != 4 || !sp->tex || !pack_solid(L(sp->tex)->slot)) return false; if (sp->mirror && r->go->tr->world().x.x < 0) sp = sp->mirror; St s; V4 t = r->color; bool grab = false; return mat_state(r->mat(), sp->tex, s, t, grab) && !grab && sprite_fills(sp, to_clip(v, r->go->tr->world()), r->flipX ? -1.f : 1.f, r->flipY ? -1.f : 1.f, s, rgba(t)); }
static void draw_sprite(SpriteRenderer* r, const View& v) {''')
# figures
rep('static void draw_l2d(L2DView* v, const View& w) {','''static bool crosses(float ax, float ay, float bx, float by) { float t0 = 0, t1 = 1, dx = bx - ax, dy = by - ay; auto cut = [&](float p, float q) { if (p == 0) return q >= 0; float r = q / p; if (p < 0) { if (r > t1) return false; t0 = std::max(t0, r); } else { if (r < t0) return false; t1 = std::min(t1, r); } return true; }; return cut(-dx, ax + 1) && cut(dx, 1 - ax) && cut(-dy, ay + 1) && cut(dy, 1 - ay); } // a line that touches the picture
static bool part_fills(Moc3Model& m, int i, const std::vector<uint16_t>& edge, const M2& t) { // no border of the part runs through the picture, and the middle is inside: then all of it is
  const MV2* p = m.posPtr[i]; for (size_t e = 0; e + 1 < edge.size(); e += 2) { float ax, ay, bx, by; t.at(p[edge[e]].x, p[edge[e]].y, 0, ax, ay); t.at(p[edge[e + 1]].x, p[edge[e + 1]].y, 0, bx, by); if (crosses(ax, ay, bx, by)) return false; }
  const uint16_t* x = m.idxPtr[i]; for (int k = 0, n = m.moc.s<int32_t>(46)[i]; k + 2 < n; k += 3) { float q[6]; for (int j = 0; j < 3; j++) t.at(p[x[k + j]].x, p[x[k + j]].y, 0, q[j * 2], q[j * 2 + 1]); float a = q[0] * q[3] - q[1] * q[2], b = q[2] * q[5] - q[3] * q[4], c = q[4] * q[1] - q[5] * q[0]; if ((a >= 0 && b >= 0 && c >= 0 && a + b + c > 0) || (a <= 0 && b <= 0 && c <= 0 && a + b + c < 0)) return true; } return false; }
static bool part_plain(L2DView* v, int i) { Moc3Model& m = *v->m; return (m.dyn[i] & 1) && clamp01(m.op[i]) * v->opacity >= .998f && !(m.con[i] & 3) && v->setOf[i] < 0; }
static int l2d_hides(L2DView* v, const M2& t) { int at = -1; for (auto& f : v->full) if (v->m->renderOrder[f.mesh] > at && part_plain(v, f.mesh) && part_fills(*v->m, f.mesh, f.edge, t)) at = v->m->renderOrder[f.mesh]; return at; } // the place of the last part that hides everything below, or -1
#ifndef __vita__
uint32_t l2d_key(const Moc& m); std::vector<uint16_t> l2d_border(const Moc3Model& m, int i); int64_t pack_id(int slot);
static void note_solid(L2DView* v, const M2& t) { // tests: writes down which parts fill the whole picture, with the places of their triangles in the picture; port/art/make_solid.py looks whether anything there is transparent
  static const char* f = getenv("SOLID"); if (!f) return; static std::unordered_map<uint64_t, std::vector<uint16_t>> edges; static std::unordered_map<uint64_t, bool> told; Moc3Model& m = *v->m; uint32_t key = l2d_key(m.moc); const int32_t *ti = m.moc.s<int32_t>(41), *in = m.moc.s<int32_t>(46), *vn = m.moc.s<int32_t>(43); for (int i = 0; i < m.moc.c[MC_MESH]; i++) { uint64_t id = (uint64_t)key << 32 | (uint32_t)i; if (told.count(id) || !in[i] || !part_plain(v, i)) continue; float b[4]; fast_box((const FP2*)m.posPtr[i], vn[i], b); if (outside(t, b[0], b[1], b[2], b[3])) continue; auto e = edges.find(id); if (e == edges.end()) e = edges.emplace(id, l2d_border(m, i)).first; if (!part_fills(m, i, e->second, t)) continue; told[id] = true; Texture* x = ti[i] < (int)v->tex.size() ? L(v->tex[ti[i]]) : nullptr; if (!x || x->slot < 0) continue; if (FILE* o = fopen(f, "a")) { fprintf(o, "%u %d %d", key, i, x->slot); for (int k = 0; k < in[i]; k++) { const MV2& q = m.uvPtr[i][m.idxPtr[i][k]]; fprintf(o, " %.5f %.5f", q.x, 1 - q.y); } fprintf(o, "\\n"); fclose(o); } } }
#endif
static void draw_l2d(L2DView* v, const View& w) {''')
rep('std::vector<int> tile(v->sets.size(), -1);','std::vector<int> tile(v->sets.size(), -1); int from = 0; if (cur == &ps[0]) { from = l2d_hides(v, t); if (from >= 0) drop_below(); else from = 0; }')
rep('for (int q = 0; q < M; q++) { int i = ord[q]; if (i < 0 || !(m.dyn[i] & 1)) continue;','for (int q = from; q < M; q++) { int i = ord[q]; if (i < 0 || !(m.dyn[i] & 1)) continue;')
rep('  if (g_l2dRow >= 0) l2d_row(v, t);','  if (g_l2dRow >= 0) l2d_row(v, t);\n  note_solid(v, t);')
rep('s.prog = mk >= 0 ? P_L2DM : P_L2D;','s.prog = mk >= 0 ? P_L2DM : op >= .998f ? P_L2DC : P_L2D;')
# canvases
rep('static void draw_canvas(Canvas* c, const View& v, int W, int H) {\n  if (c->list.empty()) return; M2 root = to_clip(v, (c->root ? c->root : c)->go->tr->world());\n  for (auto& e : c->list) { CanvasR* r = e.first;','''static int canvas_hides(Canvas* c, const View& v) { // the place of the last picture in it that hides everything below, or -1
  for (size_t i = c->list.size(); i-- > 0;) { auto& e = c->list[i]; CanvasR* r = e.first; if (e.second || r->layer || r->dead || r->vb.size() != 4 || r->ib.empty() || r->cull || r->clip || r->most != 255 || r->color.w * r->inherit < .998f || r->mats.size() > 1 || (r->tex && (r->tex->rt || r->tex->dyn || (r->tex != white_tex() && !pack_solid(L(r->tex)->slot))))) continue;
    Material* m = r->mats.empty() ? nullptr : r->mats[0]; if (nul(m)) m = default_ui_material(); L(m); St s; V4 t{r->color.x, r->color.y, r->color.z, r->color.w * r->inherit}; bool grab = false; if (!mat_state(m, r->tex, s, t, grab) || grab) continue; if (!s.tex) s.tex = white_tex(); stencil_of(m, s); Shader* sh = L(m->sh); if ((sh && sh->kind == SH_SDF) || m->f(P_AlphaClip, 0) > .5f || t.w < .998f || !plain_state(s) || !opaque(s.tex)) continue; M2 x = to_clip(v, r->go->tr->world()); Vtx q[4]; for (int k = 0; k < 4; k++) { const UIV& p = r->vb[k]; x.at(p.x, p.y, p.z, q[k].x, q[k].y); q[k].u = p.u; q[k].v = p.v; q[k].c = p.c; } if (fills(q)) return (int)i; } return -1; }
static void behind(const Item& i, const View& v) { // hidden now, but its pictures have to be there when what hides it goes away
  if (i.kind == C_SpriteRenderer) { SpriteRenderer* r = (SpriteRenderer*)i.p; Sprite* sp = L(r->sprite); if (!sp || r->color.w <= 0 || sp->pos.empty()) return; float fx = r->flipX ? -1 : 1, fy = r->flipY ? -1 : 1; if (!outside(to_clip(v, r->go->tr->world()), sp->bmin.x * fx, sp->bmin.y * fy, sp->bmax.x * fx, sp->bmax.y * fy)) tex_behind(sp->tex); }
  else if (i.kind == 1000) { for (Texture* t : ((L2DView*)i.p)->tex) tex_behind(t); } else if (i.kind == 1001) for (auto& e : ((Canvas*)i.p)->list) if (!e.first->dead && e.first->tex && e.first->most && e.first->color.w * e.first->inherit > 0) tex_behind(e.first->tex); }
static bool hides(const Item& i, const View& v) { switch (i.kind) { case C_SpriteRenderer: return sprite_hides((SpriteRenderer*)i.p, v); case 1000: { L2DView* l = (L2DView*)i.p; return !l->full.empty() && l->opacity >= .998f && l2d_hides(l, to_clip(v, l->draw->world())) >= 0; } case 1001: return canvas_hides((Canvas*)i.p, v) >= 0; } return false; }
static void draw_canvas(Canvas* c, const View& v, int W, int H) {
  if (c->list.empty()) return; M2 root = to_clip(v, (c->root ? c->root : c)->go->tr->world()); size_t from = 0; if (cur == &ps[0]) { int k = canvas_hides(c, v); if (k >= 0) { from = (size_t)k; drop_below(); } }
  for (size_t at_ = from; at_ < c->list.size(); at_++) { auto& e = c->list[at_]; CanvasR* r = e.first;''')
rep('  for (Item& i : items) switch (i.kind) {','''  size_t from = 0; if (cur == &ps[0] || (cur == &ps[1] && false)) { for (size_t k = items.size(); k-- > 0;) if (hides(items[k], v)) { from = k; break; } if (from && !(g_frame & 7)) for (size_t k = 0; k < from; k++) behind(items[k], v); }
  for (size_t k = from; k < items.size(); k++) { Item& i = items[k]; switch (i.kind) {''')
rep('case 1002: draw_walker(v); break; }\n','case 1002: draw_walker(v); break; } }\n')
rep('(cur == &ps[0] || (cur == &ps[1] && false))','(cur == &ps[0])')
rep('// ---- things a camera sees\nstruct Item { int order, queue; float dist; uint32_t serial; int kind; void* p; };','// ---- things a camera sees\nstruct Item { int order, queue; float dist; uint32_t serial; int kind; void* p; };')
# masks: packed closely
i=s.index('static void draw_masks() {\n'); j=s.index('static void target(int fb, int x, int y, int w, int h)',i)
s=s[:i]+'''static void draw_masks() { // each mask as large as on the screen, four of them share a place in the four colours
  g_frameMasks = (int)masks.size(); if (masks.empty()) return; if (!fbMask) { txMask = new_tex(maskSize, maskSize); fbMask = new_fb(txMask, 0); forget_state(); } size_t n = masks.size(); tiles.assign(n, Tile{}); std::vector<int> by(n); for (size_t i = 0; i < n; i++) by[i] = (int)i; auto size = [&](int i) { const MaskReq& r = masks[i]; return (r.y1 - r.y0) * r.sy; }; std::sort(by.begin(), by.end(), [&](int a, int b) { return size(a) > size(b); });
  const float pad = 1.5f / maskSize; float usedX = 0, usedY = 0; for (float q = 1;; q *= .85f) { float x = 0, y = 0, line = 0; bool fits = true; usedX = 0; for (size_t i = 0; i < n && fits; i += 4) { float w = 0, h = 0; size_t e = std::min(n, i + 4); for (size_t k = i; k < e; k++) { const MaskReq& r = masks[by[k]]; Tile& t = tiles[by[k]]; float dx = std::max(1e-6f, r.x1 - r.x0), dy = std::max(1e-6f, r.y1 - r.y0); t.mt[0] = std::min((1 - 2 * pad) / dx, r.sx * q / maskSize); t.mt[1] = std::min((1 - 2 * pad) / dy, r.sy * q / maskSize); w = std::max(w, dx * t.mt[0] + 2 * pad); h = std::max(h, dy * t.mt[1] + 2 * pad); }
      if (x + w > 1.0001f) { x = 0; y += line; line = 0; } if (y + h > 1.0001f) { fits = false; break; } for (size_t k = i; k < e; k++) { const MaskReq& r = masks[by[k]]; Tile& t = tiles[by[k]]; for (int c = 0; c < 4; c++) t.ch[c] = c == (int)(k - i); t.mt[2] = x + pad - r.x0 * t.mt[0]; t.mt[3] = y + pad - r.y0 * t.mt[1]; t.rc[0] = x; t.rc[1] = y; t.rc[2] = x + 2 * pad + (r.x1 - r.x0) * t.mt[0]; t.rc[3] = y + 2 * pad + (r.y1 - r.y0) * t.mt[1]; } x += w; usedX = std::max(usedX, x); line = std::max(line, h); } usedY = y + line; if (fits) break; }
  draw_into(fbMask); glViewport(0, 0, maskSize, maskSize); St s; s.dst = 1; s.adst = 1; s.prog = P_MASK; state(s); glEnable(GL_SCISSOR_TEST); glScissor(0, 0, std::min(maskSize, ((int)(usedX * maskSize) + 32) & ~31), std::min(maskSize, ((int)(usedY * maskSize) + 32) & ~31)); on.clip = -1; glClearColor(0, 0, 0, 0); glClear(GL_COLOR_BUFFER_BIT);
  for (size_t i = 0; i < n; i++) { MaskReq& r = masks[i]; Tile& t = tiles[i];
    L2DView* v = r.v; Moc3Model& m = *v->m; l2d_arrays(v); const Loc& l = loc[P_MASK]; glUniform4fv(l.u, 1, t.rc); glUniform4fv(l.mt, 1, t.mt); float xa[4] = {t.mt[0] * 2, 0, t.mt[2] * 2 - 1, 0}, xb[4] = {0, t.mt[1] * 2, t.mt[3] * 2 - 1, 0}; glUniform4fv(l.xb, 1, xb); const int32_t *in = m.moc.s<int32_t>(46), *i0 = m.moc.s<int32_t>(45), *ti = m.moc.s<int32_t>(41);
    for (int d : v->sets[r.set]) if (d >= 0 && d < m.moc.c[MC_MESH] && in[d]) { GLuint tx = ti[d] < (int)v->tex.size() ? tex_gl(v->tex[ti[d]]) : 0; on.t0 = ~0u; bind_tex(0, tx ? tx : dummyTex); glUniform4fv(l.xa, 1, xa); glUniform4fv(l.ch, 1, t.ch); /* the same again, so that vitaGL hands over the settings for every draw */ glDrawElements(GL_TRIANGLES, in[d], GL_UNSIGNED_SHORT, (void*)(size_t)(i0[d] * 2)); g_drawCalls++; } }
  glDisable(GL_SCISSOR_TEST); }
'''+s[j:]
# plain program for untinted pictures
rep('else if (tex_alpha(c.st.tex)) c.st.prog = P_ALPHA; }','else if (tex_alpha(c.st.tex)) c.st.prog = P_ALPHA; } if (c.kind == K_DRAW && (c.st.prog == P_TEX || c.st.prog == P_PMA) && untinted(c)) c.st.prog = P_COPY;')
rep('static void run(Pass& p) {\n','static bool untinted(const Cmd& c) { for (uint32_t i = c.v0; i < c.v1; i++) if (vb[i].c != ~0u) return false; return true; } // nothing to multiply: a shorter program for the graphics chip\nstatic void run(Pass& p) {\n')
rep('if (c.kind == K_L2D) { const Loc& l = loc[c.st.prog]; float xa[4]','if (c.kind == K_L2D) { const Loc& l = loc[c.st.prog]; float xa[4]')
rep('glUniform4fv(l.xa, 1, xa); glUniform4fv(l.xb, 1, xb); glUniform4fv(l.u, 1, col); if (c.mask >= 0)','glUniform4fv(l.xa, 1, xa); glUniform4fv(l.xb, 1, xb); if (l.u != -1) glUniform4fv(l.u, 1, col); if (c.mask >= 0)')
# the game's own layer: cameras below a display that hides them are not drawn
rep('for (Camera* c : cams) if (!c->target && c->display == 0) draw_camera(c, vpW, vpH);\n  std::vector<Canvas*> over;','std::vector<Canvas*> over;')
rep('View sv = screen_view(); int ro = 0; for (Canvas* c : over) { c->rorder = ro++; draw_canvas(c, sv, vpW, vpH); }','''View sv = screen_view(); int ro = 0, from = -1; for (Canvas* c : over) c->rorder = ro++; for (size_t i = over.size(); i-- > 0 && from < 0;) if (canvas_hides(over[i], sv) >= 0) from = (int)i;
  if (from < 0) { for (Camera* c : cams) if (!c->target && c->display == 0) draw_camera(c, vpW, vpH); } else if (!(g_frame & 7)) { for (Camera* c : cams) if (!c->target && c->display == 0) draw_camera(c, vpW, vpH, true); for (int i = 0; i < from; i++) behind({0, 0, 0, 0, 1001, over[(size_t)i]}, sv); } for (size_t i = (size_t)std::max(0, from); i < over.size(); i++) draw_canvas(over[i], sv, vpW, vpH);''')
rep('static void draw_camera(Camera* c, int W, int H) {\n  View v = cam_view(c); if (c->clear <= 2)','static void draw_camera(Camera* c, int W, int H, bool hidden = false) { // hidden: only sees to it that the pictures are there\n  View v = cam_view(c); if (hidden) {} else if (c->clear <= 2)')
rep('  if (!cur->rt && c == main_camera()) app_back();\n','  if (hidden) { for (Item& i : items) behind(i, v); return; }\n  if (!cur->rt && c == main_camera()) app_back();\n')
open(P+'engine/render.cpp','w').write(s)
print('ok')
