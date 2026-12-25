import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61'); from ed import F
a=F('app.cpp')
a.r("if (due.empty()) { disk_write(side_file(d.slot), std::move(f)); f = {}; } else disk_write(side_file(d.slot), f); }","if (due.empty()) { disk_write(side_file(d.slot), std::move(f)); f = {}; row = -1; } else disk_write(side_file(d.slot), f); }")
a.w()
p=F('pad.cpp')
p.r("""memset(&c, 0, sizeof c); V2 k{63 / std::max(1e-6f, s->bmax.x - s->bmin.x), 63 / std::max(1e-6f, s->bmax.y - s->bmin.y)};
  for (size_t i = 0; i + 2 < s->idx.size(); i += 3) { V2 p[3]; for (int j = 0; j < 3; j++) p[j] = {(s->pos[s->idx[i + (size_t)j]].x - s->bmin.x) * k.x, (s->pos[s->idx[i + (size_t)j]].y - s->bmin.y) * k.y}; float lo = std::min(p[0].y, std::min(p[1].y, p[2].y)), hi = std::max(p[0].y, std::max(p[1].y, p[2].y));
    for (int y = std::max(0, (int)ceilf(lo)); y < 64 && y <= hi; y++) {""",
"""memset(&c, 0, sizeof c); V2 k{63 / std::max(1e-6f, s->bmax.x - s->bmin.x), 63 / std::max(1e-6f, s->bmax.y - s->bmin.y)}; auto up = [](float v) { const int i = (int)v; return (float)i < v ? i + 1 : i; };
  static std::vector<V2> at; at.resize(s->pos.size()); for (size_t i = 0; i < at.size(); i++) at[i] = {(s->pos[i].x - s->bmin.x) * k.x, (s->pos[i].y - s->bmin.y) * k.y};
  for (size_t i = 0; i + 2 < s->idx.size(); i += 3) { const V2 p[3] = {at[s->idx[i]], at[s->idx[i + 1]], at[s->idx[i + 2]]}; const float lo = std::min(p[0].y, std::min(p[1].y, p[2].y)), hi = std::max(p[0].y, std::max(p[1].y, p[2].y)); int y = up(lo); if ((float)y > hi || (float)up(std::min(p[0].x, std::min(p[1].x, p[2].x))) > std::max(p[0].x, std::max(p[1].x, p[2].x))) continue; // most triangles are so small that none of the points lies in them
    for (y = std::max(0, y); y < 64 && y <= hi; y++) {""")
p.r("int x0 = std::max(0, (int)ceilf(u)), x1 = std::min(63, (int)v); if (x0 > x1) continue; c.row[y]","int x0 = std::max(0, up(u)), x1 = std::min(63, (int)v); if (x0 > x1) continue; c.row[y]")
p.w()
