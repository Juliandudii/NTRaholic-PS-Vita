f='/home/user/ntraholic-vita-port/port/engine/pad.cpp'; s=open(f,encoding='utf-8').read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("struct Thing { V2 a, b; SpriteRenderer* r; }; static std::vector<Thing> scenery;","struct Thing { V2 a, b; SpriteRenderer* r; Aff back; float z; }; /* back: from the scene into the picture */ static std::vector<Thing> scenery;")
one("const Aff& w = r->go->tr->world(); Thing k{{1e9f, 1e9f}, {-1e9f, -1e9f}, r};","const Aff& w = r->go->tr->world(); Thing k{{1e9f, 1e9f}, {-1e9f, -1e9f}, r, inverse(w), w.t.z};")
one("scenery.push_back(k); } }\nstatic bool on_scenery","scenery.push_back(k); }\n  std::sort(scenery.begin(), scenery.end(), [](const Thing& p, const Thing& q) { return (p.b.x - p.a.x) * (p.b.y - p.a.y) > (q.b.x - q.a.x) * (q.b.y - q.a.y); }); } // the biggest first: most places are found on them at once\nstatic bool on_scenery")
one("V3 q = inverse(k.r->go->tr->world()).pt({p.x, p.y, k.r->go->tr->world().t.z});","V3 q = k.back.pt({p.x, p.y, k.z});")
one("float hh = c->size, hw = hh * SW / SH, now = scenery_share(m, hw, hh); auto go = [&](V2 d) { float s = scenery_share(m + d * (hh * .12f), hw, hh); return s >= now ? 1.f : std::max(0.f, std::min(1.f, (s - .3f) / .2f)); };","float hh = c->size, hw = hh * SW / SH; auto go = [&](V2 d) { float s = scenery_share(m + d * (hh * .12f), hw, hh); return s >= .5f || s >= scenery_share(m, hw, hh) ? 1.f : std::max(0.f, (s - .3f) / .2f); };")
open(f,'w',encoding='utf-8').write(s)
