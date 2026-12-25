// The memory for pictures as one long row of pieces. The port divides it by itself, because the general way (vitaGL's) leaves holes that are too small for large pictures although a lot is free,
// and clears every new piece, which takes a millisecond for each megabyte. When there is no room, the row of neighbours that is missed least has to go together, so that one large place comes free at once.
#pragma once
#include <cstddef>
#include <cstdint>
#include <vector>
struct Space {
  enum { NOBODY = -1, WALL = -2 }; struct Piece { uint32_t at, size; int who; int ready; void* by; }; // who: the number of its picture, by: who shows it; ready: from this frame on nothing reads any more what lay here
  std::vector<Piece> row; uint32_t total = 0; bool untidy = false; int tidied = -1; /* in this frame it was looked through already, and nothing was given back since */ static constexpr uint32_t STEP = 64, LARGE = 1u << 20; static uint32_t up(size_t n) { return (uint32_t)((n + STEP - 1) & ~(size_t)(STEP - 1)); }
  uint32_t add(uint32_t size) { size &= ~(STEP - 1); uint32_t at = row.empty() ? 0 : row.back().at + row.back().size; if (at) { row.push_back({at, STEP, WALL, 0, nullptr}); at += STEP; } row.push_back({at, size, NOBODY, 0, nullptr}); total += size; return at; } // one more block of memory; a wall keeps pieces from reaching from one into the next
  size_t find(uint32_t at) const { size_t a = 0, b = row.size(); while (a + 1 < b) { size_t m = (a + b) / 2; (row[m].at <= at ? a : b) = m; } return a; }
  void tidy(int now) { if (!untidy || tidied == now || row.empty()) return; untidy = false; tidied = now; size_t k = 0; for (size_t i = 0; i < row.size(); i++) { if (row[i].who == NOBODY && row[i].ready > now) untidy = true; if (!i) continue; if (row[k].who == NOBODY && row[i].who == NOBODY && row[k].ready <= now && row[i].ready <= now) row[k].size += row[i].size; else if (++k != i) row[k] = row[i]; } row.resize(k + 1); } // free neighbours become one piece
  // looks for the cheapest place of that size: the pieces from first to last. cost(piece): what it means to lose this picture; less than 0: it can't go. false: there is no such place
  template <class Cost> bool best(uint32_t size, int now, Cost cost, size_t& first, size_t& last) {
    tidy(now); bool found = false; double least = 0, price = 0; uint32_t rest = 0, sum = 0; size_t a = 0; static std::vector<float> c; c.resize(row.size()); for (size_t b = 0; b < row.size(); b++) {
      const Piece& p = row[b]; c[b] = p.who == WALL ? -1.f : p.who != NOBODY ? cost(p) : p.ready <= now ? 0.f : -1.f; if (c[b] < 0) { a = b + 1; sum = 0; price = 0; continue; }
      sum += p.size; price += c[b]; while (sum - row[a].size >= size) { sum -= row[a].size; price -= c[a++]; } if (sum < size) continue; double q = price < .5 ? 0 : price; if (!found || q < least || (q == least && sum - size < rest)) { found = true; least = q; rest = sum - size; first = a; last = b; if (!rest && least == 0) break; /* free and just as large as wanted */ } }
    return found; }
  // takes that place, after its pictures have gone. Large pictures go to its upper end and small ones to its lower end, so that what stays free lies together
  uint32_t take(size_t first, size_t last, uint32_t size, int who) {
    for (size_t i = first + 1; i <= last; i++) row[first].size += row[i].size; row.erase(row.begin() + (long)first + 1, row.begin() + (long)last + 1); Piece& p = row[first]; const uint32_t rest = p.size - size; const bool top = size >= LARGE; if (!rest) { p.who = who; p.ready = 0; p.by = nullptr; return p.at; }
    Piece mine{top ? p.at + rest : p.at, size, who, 0, nullptr}, left{top ? p.at : p.at + size, rest, NOBODY, 0, nullptr}; row[first] = top ? left : mine; row.insert(row.begin() + (long)first + 1, top ? mine : left); return mine.at; }
  void give(uint32_t at, int ready) { Piece& p = row[find(at)]; p.who = NOBODY; p.ready = ready; p.by = nullptr; untidy = true; tidied = -1; }
  uint32_t free_bytes() const { uint32_t n = 0; for (const Piece& p : row) if (p.who == NOBODY) n += p.size; return n; } };
