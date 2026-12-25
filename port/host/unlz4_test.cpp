// Checks the unpacking in pieces (engine/unlz4.h) against the unpacking as a whole, on every picture of a converted pack, with pieces of random length and also with damaged data.
// unlz4_test <textures.pack> [seed]     built by "make unlz4_test" with the checks for wrong memory use
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <vector>
#include "../engine/unlz4.h"
#pragma pack(push, 1)
struct Entry { int64_t pid; uint32_t file; uint16_t w, h, x, y, cw, ch, vw, vh; uint8_t fmt, filt, wrap, z; uint32_t csize, size; uint64_t off; };
#pragma pack(pop)
static size_t pieces(const uint8_t* s, size_t n, uint8_t* out, size_t size, size_t most, bool fixed, bool& ok) { // as in engine/tex.cpp
  const size_t back = 64 << 10; std::unique_ptr<uint8_t[]> m(new uint8_t[back + most + 16]); uint8_t* const b = m.get() + back; Unlz4 z(s, n); size_t done = 0; std::vector<uint8_t> h;
  while (done < size) { size_t k = fixed ? most : 1 + (size_t)rand() % most; if (k > size - done) k = size - done; const size_t before = done < back ? done : back, got = z.more(b, k, before); if (got != k) break; memcpy(out + done, b, k); done += k; if (done < size) { const size_t keep = done < back ? done : back; memmove(b - keep, b + k - keep, keep); } }
  ok = done == size && z.over(); return done; }
int main(int argc, char** argv) {
  FILE* f = argc > 1 ? fopen(argv[1], "rb") : nullptr; if (!f) { puts("unlz4_test <textures.pack> [seed]"); return 2; } srand(argc > 2 ? (unsigned)atoi(argv[2]) : 1); uint32_t h[4]; if (fread(h, 4, 4, f) != 4) return 2; std::vector<Entry> t(h[2]); if (fread(t.data(), sizeof(Entry), t.size(), f) != t.size()) return 2;
  size_t bytes = 0, wrong = 0, broken = 0, noticed = 0; for (size_t i = 0; i < t.size(); i++) { const Entry& e = t[i]; std::unique_ptr<uint8_t[]> s(new uint8_t[e.csize]), a(new uint8_t[e.size]), b(new uint8_t[e.size]); if (fseek(f, (long)e.off, SEEK_SET) || fread(s.get(), 1, e.csize, f) != e.csize) return 2;
    bool ok = false; if (!unlz4(s.get(), e.csize, a.get(), e.size)) { wrong++; continue; } bytes += e.size; const size_t most = i % 3 == 0 ? 192 << 10 : i % 3 == 1 ? 1 + (size_t)rand() % 5000 : 1 + (size_t)rand() % 300000; pieces(s.get(), e.csize, b.get(), e.size, most, i % 3 == 0, ok); if (!ok || memcmp(a.get(), b.get(), e.size)) { wrong++; printf("picture %zu differs\n", i); }
    if (e.size < 400000 || i % 10 == 0) { broken++; for (int k = 1 + rand() % 4; k--;) s[(size_t)rand() % e.csize] = (uint8_t)rand(); size_t cut = rand() % 3 ? e.csize : (size_t)rand() % e.csize; std::unique_ptr<uint8_t[]> c(new uint8_t[cut + 1]); memcpy(c.get(), s.get(), cut); pieces(c.get(), cut, b.get(), e.size, 192 << 10, true, ok); noticed += !ok; } }
  printf("%zu pictures, %.0f MB: %zu wrong; %zu damaged ones, noticed %zu, no access outside of the buffers\n", t.size(), (double)bytes / 1048576, wrong, broken, noticed); return wrong ? 1 : 0; }
