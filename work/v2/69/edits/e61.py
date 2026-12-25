import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('engine/home.h','L_RIDE, L_WAY };','L_RIDE, L_WAY, L_LAND };')
R='engine/render.cpp'
sub(R,'#include "input.h"\n#include "fast.h"','#include "input.h"\n#include "fast.h"\n#include "land.h"\n#include "home.h"')
sub(R,"static void draw_canvas(Canvas* c, const View& v, int W, int H) {","""static void draw_land(const View& v, float a) { // what lies around the room, see land.h
  static std::vector<LandPiece> all; if (v.m[0] <= 0 || v.m[5] <= 0) return; const bool full = land_pieces({(-1 - v.m[3]) / v.m[0], (-1 - v.m[7]) / v.m[5]}, {(1 - v.m[3]) / v.m[0], (1 - v.m[7]) / v.m[5]}, v.m[5] * vpH * .5f, all); if (cur == &ps[0] && a > .998f) drop_below(); if (cur == &ps[0]) { cur->bare = full && a > .998f; const uint32_t f = land_flat(); if (!cur->clears.empty()) cur->clears[0].second = {(f & 255) / 255.f, (f >> 8 & 255) / 255.f, (f >> 16 & 255) / 255.f, 1}; }
  for (int flat = 1; flat >= 0; flat--) for (const LandPiece& p : all) { if (flat != !p.t) continue; St s; s.tex = p.t ? p.t : white_tex(); if (a > .998f) s.dst = s.adst = 0; const uint32_t c = p.t ? rgba({1, 1, 1, a}) : (land_flat() & 0xffffff) | (uint32_t)(a * 255) << 24; const float x0 = v.m[0] * p.x0 + v.m[3], x1 = v.m[0] * p.x1 + v.m[3], y0 = v.m[5] * p.y0 + v.m[7], y1 = v.m[5] * p.y1 + v.m[7]; const Vtx q[4] = {{x0, y0, p.u0, p.v0, c}, {x1, y0, p.u1, p.v0, c}, {x1, y1, p.u1, p.v1, c}, {x0, y1, p.u0, p.v1, c}}; quad(s, q); } }
static void draw_canvas(Canvas* c, const View& v, int W, int H) {""")
sub(R,"if (r->layer) { app_layer(r->layer, r->inherit); continue; }","if (r->layer == L_LAND) { draw_land(v, r->inherit); continue; } if (r->layer) { app_layer(r->layer, r->inherit); continue; }")
T='engine/tailor.cpp'
sub(T,'#include "app.h"\n','#include "app.h"\n#include "land.h"\n')
sub(T,'swapped_ = swapped; bool ok = port_open(dir + "/port.pack", swapped);','swapped_ = swapped; bool ok = port_open(dir + "/port.pack", swapped); if (ok) land_open(dir + "/land.pack");')
sub(T,"void tailor_scene(const std::string& s) {\n","void tailor_scene(const std::string& s) {\n  land_scene(s);\n")
P='engine/pad.cpp'
sub(P,"static V2 cam_edge(V2 v) { // slows the camera down where it would leave the scenery\n  Camera* c = main_camera(); if (!c) return v;","static V2 cam_edge(V2 v) { // slows the camera down where it would leave the scenery\n  Camera* c = main_camera(); if (!c) return v; if (land_on()) { const V3 t = c->go->tr->world().t; if (v.x) v.x *= land_ease({t.x, t.y}, c->size, {v.x, 0}); if (v.y) v.y *= land_ease({t.x, t.y}, c->size, {0, v.y}); return v; }")
