// Tests the division of the picture memory (engine/space.h): many random pictures come and go; no two may ever lie on each other, none may reach over the edge of a block or on memory that is still being read,
// and the place that is chosen must be the cheapest there is.
#include "../engine/space.h"
#include <cstdio>
#include <cstdlib>
#include <map>
#include <random>
int main(int argc, char** argv) {
  std::mt19937 r(argc > 1 ? (unsigned)atoi(argv[1]) : 1); auto rnd = [&](uint32_t n) { return (uint32_t)(r() % n); }; long asked = 0, refused = 0, lost = 0, checks = 0; double sumFull = 0;
  for (int round = 0; round < 12; round++) {
    Space s; std::vector<std::pair<uint32_t, uint32_t>> blocks; const int nb = 1 + (int)rnd(3); for (int i = 0; i < nb; i++) { uint32_t n = (4 + rnd(80)) << 20; blocks.push_back({s.add(n), n}); }
    struct Pic { uint32_t at, size; int used; }; std::map<int, Pic> in; struct Read { uint32_t at, size; int until; }; std::vector<Read> reads; int next = 0;
    for (int now = 0; now < 4000; now++) {
      for (size_t i = 0; i < reads.size();) if (reads[i].until <= now) { reads[i] = reads.back(); reads.pop_back(); } else i++;
      for (auto& p : in) if (rnd(20) == 0) p.second.used = now; // shown
      for (int k = (int)rnd(4); k-- > 0;) {
        const uint32_t size = Space::up(64 + (rnd(3) == 0 ? 66496 /* a square of the painted surroundings: many of the same size */ : rnd(3) ? rnd(300 << 10) : rnd(3) ? rnd(2 << 20) : rnd(8 << 20))); asked++; auto cost = [&](const Space::Piece& p) { const Pic& q = in.at(p.who); return now - q.used < 5 ? -1.f : (float)q.size / (float)(now - q.used); };
        size_t a = 0, b = 0; const bool ok = s.best(size, now, cost, a, b);
        { double least = -1; for (size_t i = 0; i < s.row.size(); i++) { double c = 0; uint32_t n = 0; for (size_t j = i; j < s.row.size() && n < size; j++) { const auto& p = s.row[j]; float f = p.who == Space::WALL ? -1 : p.who >= 0 ? cost(p) : p.ready <= now ? 0 : -1; if (f < 0) break; c += f; n += p.size; } if (n >= size && (least < 0 || c < least)) least = c; } checks++;
          if (ok != (least >= 0)) { printf("place %s although there is %s\n", ok ? "found" : "not found", ok ? "none" : "one"); return 1; } if (ok) { double c = 0; for (size_t i = a; i <= b; i++) if (s.row[i].who >= 0) c += cost(s.row[i]); if (c > least * 1.0001 + 1) { printf("chose a place for %g, the best costs %g\n", c, least); return 1; } } }
        if (!ok) { refused++; continue; } for (size_t i = a; i <= b; i++) if (s.row[i].who >= 0) { in.erase(s.row[i].who); s.give(s.row[i].at, 0); lost++; }
        const uint32_t at = s.take(a, b, size, next); bool inside = at % Space::STEP == 0; { bool any = false; for (auto& q : blocks) any |= at >= q.first && at + size <= q.first + q.second; inside &= any; } if (!inside) { printf("reaches out of its block\n"); return 1; }
        for (auto& p : in) if (at < p.second.at + p.second.size && p.second.at < at + size) { printf("lies on another picture\n"); return 1; } for (auto& q : reads) if (at < q.at + q.size && q.at < at + size) { printf("lies where the chip still reads\n"); return 1; } in[next++] = {at, size, now}; }
      if (rnd(3) == 0 && !in.empty()) { auto i = in.lower_bound((int)rnd((uint32_t)next)); if (i != in.end()) { const Pic q = i->second; s.give(q.at, q.used + 5); if (q.used + 5 > now) reads.push_back({q.at, q.size, q.used + 5}); in.erase(i); } } // a scene ends, a picture is dropped
      if (now % 1000 == 999) { uint32_t n = 0; for (auto& p : in) n += p.second.size; sumFull += (double)n / s.total; if (n + s.free_bytes() != s.total) { printf("bytes got lost: %u + %u of %u\n", n, s.free_bytes(), s.total); return 1; } } } }
  printf("%ld pictures, %ld had no place, %ld had to go, %ld places compared, memory %.0f %% full: no errors\n", asked, refused, lost, checks, sumFull / 48 * 100); return 0; }
