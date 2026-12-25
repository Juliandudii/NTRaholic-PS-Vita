f='/home/user/ntraholic-vita-port/port/engine/pad.cpp'; s=open(f,encoding='utf-8').read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("struct Thing { V2 a, b; SpriteRenderer* r; Aff back; float z; }; /* back: from the scene into the picture */ static std::vector<Thing> scenery;",
"""struct Cover { uint64_t row[64]; }; // which parts of a picture are painted, as 64 x 64 squares: a street's pictures have thousands of triangles, too many to ask them all again and again
struct Thing { V2 a, b; SpriteRenderer* r; Aff back; float z; Sprite* s; const Cover* c; }; /* back: from the scene into the picture */ static std::vector<Thing> scenery; static std::unordered_map<int, Cover> covers; static int coversAt = -1;
static const Cover* cover(Sprite* s) {
  auto it = covers.find(s->id); if (it != covers.end()) return &it->second; Cover& c = covers[s->id]; memset(&c, 0, sizeof c); V2 k{64 / std::max(1e-6f, s->bmax.x - s->bmin.x), 64 / std::max(1e-6f, s->bmax.y - s->bmin.y)};
  for (size_t i = 0; i + 2 < s->idx.size(); i += 3) { V2 p[3]; for (int j = 0; j < 3; j++) p[j] = {(s->pos[s->idx[i + (size_t)j]].x - s->bmin.x) * k.x, (s->pos[s->idx[i + (size_t)j]].y - s->bmin.y) * k.y}; float lo = std::min(p[0].y, std::min(p[1].y, p[2].y)), hi = std::max(p[0].y, std::max(p[1].y, p[2].y));
    for (int y = std::max(0, (int)(lo + .5f)); y < 64 && y + .5f <= hi; y++) { float m = y + .5f, u = 1e9f, v = -1e9f; for (int j = 0; j < 3; j++) { V2 a = p[j], b = p[(j + 1) % 3]; if ((a.y > m) == (b.y > m)) continue; float x = a.x + (b.x - a.x) * (m - a.y) / (b.y - a.y); u = std::min(u, x); v = std::max(v, x); } int x0 = std::max(0, (int)(u + .5f)), x1 = std::min(63, (int)(v - .5f)); if (v < .5f || x0 > x1) continue; c.row[y] |= (~0ull >> (63 - (x1 - x0))) << x0; } }
  return &c; }""")
one("sceneryAt = frameNo; scenery.clear(); for (Renderer* q : g_rends)","sceneryAt = frameNo; scenery.clear(); if (coversAt != g_sceneNo || covers.size() > 400) { coversAt = g_sceneNo; covers.clear(); } for (Renderer* q : g_rends)")
one("r, inverse(w), w.t.z};","r, inverse(w), w.t.z, s, nullptr};")
a=s.index("if (k.r->flipX) q.x = -q.x; if (k.r->flipY) q.y = -q.y; auto side ="); b=s.index("\n",a)
s=s[:a]+"if (k.r->flipX) q.x = -q.x; if (k.r->flipY) q.y = -q.y; if (!k.c || k.s != s) { k.s = s; k.c = cover(s); } int x = (int)((q.x - s->bmin.x) / (s->bmax.x - s->bmin.x) * 64), y = (int)((q.y - s->bmin.y) / (s->bmax.y - s->bmin.y) * 64); if (x >= 0 && y >= 0 && x < 64 && y < 64 && k.c->row[y] >> x & 1) return true; } return false; }"+s[b:]
open(f,'w',encoding='utf-8').write(s)
