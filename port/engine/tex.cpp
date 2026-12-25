// Pictures of the converted pack: found by data file and object id, read and unpacked by a background thread ahead of their use, dropped again when memory runs short.
#include "gfx.h"
#include "gl.h"
#include "space.h"
#include "sys.h"
#include "unlz4.h"
#include <atomic>
#include <deque>
enum { F_RGBA, F_A8 = 4, F_P8, F_P4 }; // 256 or 16 colours: the palette (RGBA), then the pixels, two per byte with 16 colours. All colours are multiplied by their alpha
struct Entry { int64_t pid; uint32_t file; uint16_t w, h, x, y, cw, ch, vw, vh; uint8_t fmt, filt, wrap, z; uint32_t csize, size; uint64_t off; }; static_assert(sizeof(Entry) == 48, "pack entry"); // w, h: the game's picture; x, y, cw, ch: the part of it that is kept; vw, vh: its stored size; z: 128 nothing in it is transparent, and which version it is: 0 the largest, then the smaller ones, which follow it in the table; 64: a square of land.pack, with the colours for x times of day before its pixels (256 reds, greens and blues each), of which this entry uses number y
static std::vector<Entry> ent, own; static size_t nGame; static DataFile pf, pfBg; /* the background thread has its own */ // the game's pictures first, then the port's own (port.pack)
static std::unordered_map<std::string, uint32_t> crcs; size_t g_texBudget = 150u << 20; static size_t texTotal; static std::vector<Texture*> live;
// A picture on its way: asked for by the main thread (which also makes room in the graphics memory), read, unpacked and put there by the background thread, or by the main thread itself when it can't wait. state: 1 waiting, 2 being worked on, 3 ready; whoever sets 2 has the rest of it to itself
static uint32_t revs; bool g_texPlain; struct Job { uint8_t state = 0; bool urgent = false; int asked = 0; GLuint gl = 0; uint8_t *pal = nullptr, *px = nullptr; int at = -1; /* its place in the picture memory */ std::unique_ptr<uint8_t[]> d; }; static std::vector<Job> jobs; static std::atomic<int> waiting{0}; /* bytes that are asked for and not ready yet */ static std::deque<int> urgent, soon; static Mutex mx; static Sem sem;
static std::vector<int> later; /* by picture: its number in the list of what is kept ready, or -1 */ static std::vector<int> drawn; /* the last frame that drew it */ static std::vector<Texture*> held; static std::vector<int> early; static size_t earlyBytes; // by picture: the texture that has it now; pictures that were asked for in advance and are not used yet, and the main memory they take
#ifndef __vita__
static FILE* order_file() { static FILE* f; static bool looked; if (!looked) { looked = true; if (const char* n = getenv("ORDER")) if ((f = fopen(n, "w"))) setvbuf(f, nullptr, _IOLBF, 4096); } return f; } // tests: records which pictures turn up when
#endif
static uint32_t crc(const std::string& s) { uint32_t c = ~0u; for (unsigned char ch : s) { c ^= ch; for (int k = 0; k < 8; k++) c = c >> 1 ^ (c & 1 ? 0xEDB88320u : 0); } return ~c; }

// as many pictures as there is room for stay in memory, still packed. The converter puts those first that are needed often and all small ones, so that hardly any has to come from the card later
static uint8_t* kept; static int64_t keptAt, keptEnd; static std::atomic<int64_t> keptHave{0}; static std::vector<uint8_t> portMem, landMem; static size_t nPort; /* the port's pictures without the squares of land.pack, which come after them */ static DataFile lf, lfBg; struct LandPart { int64_t from, to; }; static std::vector<LandPart> landParts; /* places that share squares */ static std::atomic<int> landWant{-1}, landNow{-1}; /* whose squares belong in memory: only the main thread changes the first, only the loader the second and the memory itself */ static std::atomic<size_t> landHave{0}; std::atomic<size_t> g_texRead{0}, g_texCard{0}, g_texOut{0}, g_texBusy{0}; double g_texWait; int g_texWaits; // packed bytes read; pictures read from the card; bytes unpacked and the microseconds it took; time the main thread had to spend on getting pictures, and how often
static bool kept_ahead() { int64_t at = keptHave.load(std::memory_order_relaxed); if (!kept || at >= keptEnd) return false; size_t n = (size_t)std::min<int64_t>(64 << 10, keptEnd - at); /* small pieces: something urgent may be waiting for the card */ if (!pfBg.read(at, kept + (at - keptAt), n)) return false; keptHave.store(at + (int64_t)n, std::memory_order_release); return true; }
static bool land_ahead() { const int w = landWant.load(std::memory_order_acquire); if (w < 0) return false; if (w != landNow.load(std::memory_order_relaxed)) { landHave.store(0, std::memory_order_release); landNow.store(w, std::memory_order_release); } const LandPart& p = landParts[(size_t)w]; const size_t at = landHave.load(std::memory_order_relaxed), all = (size_t)(p.to - p.from); if (at >= all) return false; const size_t n = std::min<size_t>(64 << 10, all - at); if (!lfBg.read(p.from + (int64_t)at, landMem.data() + at, n)) return false; landHave.store(at + n, std::memory_order_release); return true; }
static const uint8_t* land_here(const Entry& e) { const int w = landWant.load(std::memory_order_acquire); if (w < 0 || w != landNow.load(std::memory_order_acquire)) return nullptr; const LandPart& p = landParts[(size_t)w]; const int64_t at = (int64_t)e.off - p.from; return at >= 0 && at + (int64_t)e.csize <= (int64_t)landHave.load(std::memory_order_acquire) ? landMem.data() + at : nullptr; } // nothing that is there already changes before the main thread wants another place
struct Desk { std::vector<uint8_t> packed; std::unique_ptr<uint8_t[]> piece; }; // what a thread needs for unpacking
static const uint8_t* packed(int slot, DataFile& f, Desk& t) {
  const Entry& e = ent[slot]; g_texRead += e.csize; if ((size_t)slot >= nGame + nPort) { if (const uint8_t* p = land_here(e)) return p; t.packed.resize(e.csize); g_texCard++; if ((&f == &pf ? lf : lfBg).read((int64_t)e.off, t.packed.data(), e.csize)) return t.packed.data(); LOG("land.pack: short read"); return nullptr; } if ((size_t)slot >= nGame) return e.off + e.csize > portMem.size() ? nullptr : portMem.data() + e.off; if (kept && (int64_t)e.off >= keptAt && (int64_t)(e.off + e.csize) <= keptHave.load(std::memory_order_acquire)) return kept + ((int64_t)e.off - keptAt);
  t.packed.resize(e.csize); g_texCard++; if (f.read((int64_t)e.off, t.packed.data(), e.csize)) return t.packed.data(); LOG("picture pack: short read"); return nullptr; }
static bool fetch(int slot, uint8_t* out, DataFile& f, Desk& t) { // out: room for e.size bytes
  const Entry& e = ent[slot]; const uint8_t* s = packed(slot, f, t); if (!s) return false; if (unlz4(s, e.csize, out, e.size)) { if (e.z & 64) { uint8_t c[768]; memcpy(c, out + 768u * e.y, 768); uint8_t* px = out + 768u * e.x; const size_t n = (size_t)e.vw * e.vh; if (px != out + 1024) memmove(out + 1024, px, n); for (int i = 0; i < 256; i++) { out[i * 4] = c[i]; out[i * 4 + 1] = c[256 + i]; out[i * 4 + 2] = c[512 + i]; out[i * 4 + 3] = 255; } } /* only the colours for this time of day */ return true; } LOG("picture pack: damaged entry %d", slot); return false; }
#ifdef __vita__
struct Pour { // takes a picture piece by piece to the graphics memory: first its colours, then its rows. There the rows are a multiple of eight long, and of two pixels in a byte the first is the lower half
  uint8_t *pal, *px; size_t colours, row, gap, left, skip = 0, mine = 0, head = 0; /* a square of land.pack: the colours of other times of day before the ones it uses, those and all of them */ bool two;
  Pour(const Entry& e, uint8_t* pal_, uint8_t* px_) : pal(pal_), px(px_) { const size_t W = (e.vw + 7u) & ~7u, b = e.fmt == F_RGBA ? 4 : 1; two = e.fmt == F_P4; colours = two ? 64 : e.fmt == F_P8 ? 1024 : 0; left = row = two ? (e.vw + 1u) / 2 : e.vw * b; gap = (two ? W / 2 : W * b) - row; if (e.z & 64) { colours = 0; head = 768u * e.x; skip = 768u * e.y; } }
  static void swapped(uint8_t* o, const uint8_t* d, size_t n) { size_t i = 0; for (; i + 16 <= n; i += 16) { uint8x16_t v = vld1q_u8(d + i); vst1q_u8(o + i, vorrq_u8(vshlq_n_u8(v, 4), vshrq_n_u8(v, 4))); } for (; i < n; i++) o[i] = (uint8_t)(d[i] << 4 | d[i] >> 4); }
  void put(const uint8_t* d, size_t n) { for (; head && n; head--, n--, d++) { if (skip) { skip--; continue; } if (mine < 768) { uint8_t* c = pal + (mine & 255) * 4; c[mine >> 8] = *d; c[3] = 255; mine++; } } if (colours) { const size_t k = std::min(n, colours); memcpy(pal, d, k); pal += k; d += k; n -= k; colours -= k; }
    while (n) { const size_t k = gap ? std::min(n, left) : n; if (two) swapped(px, d, k); else memcpy(px, d, k); px += k; d += k; n -= k; if (gap && !(left -= k)) { px += gap; left = row; } } } };
static bool pour(int slot, uint8_t* pal, uint8_t* px, DataFile& f, Desk& t) { // unpacks it straight to its place, in pieces that stay in the cache
  const Entry& e = ent[slot]; const uint8_t* s = packed(slot, f, t); if (!s) return false; enum : size_t { BACK = 64 << 10, PIECE = 192 << 10 }; if (!t.piece) t.piece.reset(new uint8_t[BACK + PIECE + 32]); uint8_t* const b = t.piece.get() + BACK; Unlz4 z(s, e.csize); Pour to(e, pal, px);
  for (size_t done = 0; done < e.size;) { const size_t n = std::min<size_t>(PIECE, e.size - done); if (z.more(b, n, std::min<size_t>(done, BACK)) != n) break; to.put(b, n); done += n; if (done < e.size) memcpy(b - BACK, b + n - BACK, BACK); } if (z.over()) return true; LOG("picture pack: damaged entry %d", slot); return false; }
#endif
#ifdef __vita__
enum { A8 = 1 }; // bytes a pixel of a picture that is only alpha takes
#else
enum { A8 = 2 };
#endif
static bool halved(const Entry& e) { return g_texPlain && (e.fmt == F_P8 || e.fmt == F_P4) && e.vw * e.vh > 1 << 16; } // the setting "Compatible pictures": full colours instead of palettes, and the larger pictures in half the size, so that they need no more memory
static uint32_t room_for(const Entry& e) { if (e.fmt == F_A8) return e.size * A8; bool pal = e.fmt == F_P8 || e.fmt == F_P4;
  if (pal && g_texPlain) { int k = halved(e); return (((uint32_t)(e.vw + k) >> k) + 7 & ~7u) * ((uint32_t)(e.vh + k) >> k) * 4; } uint32_t w = (e.vw + 7u) & ~7u; return e.fmt == F_P8 ? w * e.vh + 1024 : e.fmt == F_P4 ? w / 2 * e.vh + 64 : pal ? 0 : w * e.vh * 4; }
static GLsizei gl_size(const Entry& e) { return (GLsizei)(e.z & 64 ? 1024u + e.vw * e.vh : e.size); } // what vitaGL is told
static size_t full_size(const Entry& e) { const int k = halved(e); return (size_t)((e.vw + k) >> k) * (size_t)((e.vh + k) >> k) * 4; }
static void full_colours(const Entry& e, const uint8_t* d, uint32_t* o) { // palette and numbers become colours, with "Compatible pictures" those of larger ones in half the size: each the average of four. There the result may lie in the same memory, if both end at the same place
  uint32_t pal[256]; const int n = e.fmt == F_P8 ? 256 : 16, w = e.vw, h = e.vh, k = halved(e), W = (w + k) >> k, H = (h + k) >> k; memcpy(pal, d, (size_t)n * 4); d += n * 4; const size_t row = n == 256 ? (size_t)w : (size_t)(w + 1) / 2; std::vector<uint32_t> two((size_t)w * 2 * (size_t)k);
  auto line = [&](int y, uint32_t* q) { const uint8_t* p = d + row * (size_t)y; if (n == 256) for (int x = 0; x < w; x++) q[x] = pal[p[x]]; else for (int x = 0; x < w; x++) q[x] = pal[x & 1 ? p[x >> 1] & 15 : p[x >> 1] >> 4]; };
  if (!k) { for (int y = 0; y < h; y++) line(y, o + (size_t)w * y); return; }
  for (int y = 0; y < H; y++) { uint32_t *a = two.data(), *b = a + w; line(2 * y, a); line(std::min(2 * y + 1, h - 1), b); for (int x = 0; x < W; x++) { int i = 2 * x, j = std::min(i + 1, w - 1); uint32_t p = a[i], q = a[j], r = b[i], s = b[j]; const uint32_t m = 0xff00ff, c = 0x20002; *o++ = ((p & m) + (q & m) + (r & m) + (s & m) + c) >> 2 & m | (((p >> 8 & m) + (q >> 8 & m) + (r >> 8 & m) + (s >> 8 & m) + c) >> 2 & m) << 8; } } }
static int laid_size(const Entry& e) { return (int)(g_texPlain ? room_for(e) : e.size); }
static std::atomic<int> laid{0}; // bytes that lie unpacked in the normal memory until they are shown (only with compatible pictures)
static void work(int slot, DataFile& f, Desk& t) { // the job must be in state 2
  const double t0 = real_now(); const Entry& e = ent[slot]; Job& j = jobs[slot];
#ifdef __vita__
  if (j.px) { if (!pour(slot, j.pal, j.px, f, t)) memset(j.px, 0, room_for(e) - (e.fmt == F_P8 ? 1024 : e.fmt == F_P4 ? 64 : 0)); asm volatile("dsb sy" ::: "memory"); /* out of this core before the chip is told to draw it */ g_texOut += e.size; g_texBusy += (size_t)((real_now() - t0) * 1e6); waiting -= (int)e.size; Lock l(mx); j.state = 3; return; }
#endif
  laid += laid_size(e); const bool plain = g_texPlain && (e.fmt == F_P8 || e.fmt == F_P4), same = plain && halved(e); const size_t n = same ? std::max((size_t)e.size, full_size(e)) : e.size; std::unique_ptr<uint8_t[]> d(new uint8_t[n]); uint8_t* raw = d.get() + (n - e.size); if (!fetch(slot, raw, f, t)) memset(raw, 0, e.size);
  if (same) full_colours(e, raw, (uint32_t*)d.get()); else if (plain) { std::unique_ptr<uint8_t[]> q(new uint8_t[full_size(e)]); full_colours(e, raw, (uint32_t*)q.get()); d.swap(q); }
  g_texOut += e.size; g_texBusy += (size_t)((real_now() - t0) * 1e6); waiting -= (int)e.size; Lock l(mx); j.d.swap(d); j.state = 3; }
static void used_up(int slot) { laid -= laid_size(ent[slot]); if (g_texPlain) sem.post(); }
static int take(bool any) { Lock l(mx); for (auto* q : {&urgent, &soon}) { while (!q->empty()) { int s = q->front(); if (g_texPlain && laid > 8 << 20) return -1; /* a whole place at once would not fit; it goes on when one of them is used, see used_up */ q->pop_front(); if (jobs[s].state == 1) { jobs[s].state = 2; return s; } } if (!any) break; } return -1; }
bool objects_ahead(); static void loader() { Desk t; for (bool more = true;;) { if (more) { if (!sem.poll()) { more = objects_ahead() || land_ahead() || kept_ahead(); continue; } } else { sem.wait(); more = landWant.load(std::memory_order_acquire) != landNow.load(std::memory_order_relaxed); } int s = take(true); if (s >= 0) { work(s, pfBg, t); if (g_texPlain) sem.post(); } } } // between the pictures it brings the rest of the data to memory
static bool table(DataFile& f, const std::string& file, std::vector<Entry>& v) { if (!f.open(file)) { LOG("no picture pack at %s", file.c_str()); return false; } uint32_t h[4]; if (!f.read(0, h, 16) || h[0] != 0x5058544e || h[1] != 2) { LOG("%s is not usable (made by another version of the converter?)", file.c_str()); return false; } v.resize(h[2]); if (!f.read(16, v.data(), sizeof(Entry) * h[2])) { LOG("%s is cut short", file.c_str()); v.clear(); return false; } return true; }
static std::vector<int> ownAt; /* by its number in port.pack: which of them it is here */ bool port_open(const std::string& file, bool swapped) { std::vector<Entry> v; DataFile f; if (!table(f, file, v)) return false; portMem.resize((size_t)f.size); if (!f.read(0, portMem.data(), portMem.size())) { portMem.clear(); return false; } for (Entry& e : v) { ownAt.push_back(!e.z || e.z == 1 + swapped ? (int)own.size() : -1); if (ownAt.back() >= 0) own.push_back(e); } for (size_t i = 0; i < v.size(); i++) if (ownAt[i] < 0) for (size_t k = 0; k < own.size(); k++) if (own[k].pid == v[i].pid) ownAt[i] = (int)k; nPort = own.size(); return true; } // before pack_open; swapped: this console confirms with the circle
bool land_file(const std::string& file, std::vector<uint8_t>& facts) { // after port_open: the squares of what lies around the rooms, by number. The first entry holds what the program has to know about them; the squares themselves come to memory in the background
  std::vector<Entry> v; if (own.size() != nPort || !table(lf, file, v) || v.size() < 2 || v[0].pid != -1 || !lfBg.open(file)) return false; facts.resize(v[0].size); if (!lf.read((int64_t)v[0].off, facts.data(), facts.size())) return false; for (size_t i = 1; i < v.size(); i++) if (v[i].pid < v[i - 1].pid || !(v[i].z & 64) || v[i].y >= v[i].x) return false; own.insert(own.end(), v.begin() + 1, v.end()); return true; }
int land_part(int first, int last) { LandPart p{INT64_MAX, 0}; for (size_t i = nPort; i < own.size(); i++) if (own[i].pid >= first * 4 && own[i].pid < last * 4 + 4) { p.from = std::min(p.from, (int64_t)own[i].off); p.to = std::max(p.to, (int64_t)(own[i].off + own[i].csize)); } if (p.to <= p.from) return -1; landParts.push_back(p); if (const size_t n = (size_t)(p.to - p.from); landMem.size() < n) { std::vector<uint8_t>().swap(landMem); std::vector<uint8_t>(n).swap(landMem); } return (int)landParts.size() - 1; } // before the loader begins
void land_want(int part) { if (part < 0 || part == landWant.load(std::memory_order_relaxed)) return; landWant.store(part, std::memory_order_release); sem.post(); }
int land_slot(int number, int look) { static std::vector<int> at; if (at.empty()) { at.assign(1, -1); for (size_t i = nGame + nPort; i < ent.size(); i++) { const size_t k = (size_t)ent[i].pid; if (at.size() <= k) at.resize(k + 1, -1); at[k] = (int)i; } } const size_t k = (size_t)number * 4 + (size_t)look; return k < at.size() ? at[k] : -1; }
bool pack_open(const std::string& file) {
  bool ok = table(pf, file, ent) && pfBg.open(file); nGame = ent.size(); if (ok) { keptAt = (int64_t)(16 + sizeof(Entry) * nGame); int64_t most = std::min<int64_t>(pf.size, keptAt + (int64_t)sys_spare()); keptEnd = keptAt; for (const Entry& e : ent) if ((int64_t)(e.off + e.csize) <= most) keptEnd = std::max(keptEnd, (int64_t)(e.off + e.csize)); if (keptEnd - keptAt > 1 << 20) kept = (uint8_t*)sys_block((size_t)(keptEnd - keptAt)); keptHave = keptAt; LOG("%u of %u MB of packed pictures stay in memory", (unsigned)(kept ? (keptEnd - keptAt) >> 20 : 0), (unsigned)(pf.size >> 20)); }
  ent.insert(ent.end(), own.begin(), own.end()); jobs = std::vector<Job>(ent.size()); held.resize(ent.size()); later.assign(ent.size(), -1); drawn.assign(ent.size(), -9); sys_thread(loader, T_LOADER); return ok; }
static int own_find(uint32_t c, int64_t pid) { static std::unordered_map<uint64_t, int> at; auto key = [](uint32_t f, int64_t p) { return (uint64_t)f << 32 ^ (uint64_t)p; }; if (at.empty()) for (size_t i = nGame; i < nGame + nPort; i++) at.emplace(key(ent[i].file, ent[i].pid), (int)i); auto i = at.find(key(c, pid)); return i != at.end() && ent[(size_t)i->second].pid == pid && ent[(size_t)i->second].file == c ? i->second : -1; }
bool pack_own(int slot) { return slot >= 0 && (size_t)slot >= nGame; } int pack_named(const char* name) { static uint32_t c = crc("port"); return own_find(c, crc(name)); }
int pack_find(const std::string& file, int64_t pid) { auto it = crcs.find(file); uint32_t c = it != crcs.end() ? it->second : (crcs[file] = crc(file)); int o = own_find(c, pid); if (o >= 0) return o; auto z = ent.begin() + nGame, e = std::lower_bound(ent.begin(), z, std::make_pair(c, pid), [](const Entry& a, const std::pair<uint32_t, int64_t>& b) { return a.file != b.first ? a.file < b.first : a.pid < b.second; }); return e != z && e->file == c && e->pid == pid ? (int)(e - ent.begin()) : -1; }
void pack_size(int s, int& w, int& h) { w = ent[s].w; h = ent[s].h; } void pack_part(int s, V4& r) { const Entry& e = ent[s]; r = {(float)e.x, (float)e.y, (float)e.cw, (float)e.ch}; } static int versions(int s) { int n = 0; while ((size_t)(s + n + 1) < nGame && ent[s + n + 1].pid == ent[s].pid && ent[s + n + 1].file == ent[s].file) n++; return n; } /* how many smaller ones there are */ int pack_first(int s) { return (size_t)s < nGame ? s - (ent[s].z & 15) : s; } float pack_rate(int s) { if ((size_t)s < nGame) s += versions(s); const Entry& e = ent[s]; return e.cw ? (float)e.vw / e.cw : 1; } bool pack_solid(int s) { return s >= 0 && (size_t)s < nGame && (ent[s].z & 128); } /* nothing in it is transparent */ bool tex_alpha(Texture* t) { return t->alpha8 || (t->slot >= 0 && ent[t->slot].fmt == F_A8); }
#ifndef __vita__
bool pack_facts(int s, uint32_t& file, int64_t& pid, int& vw, int& vh, int& fmt, int& filt) { if (s < 0 || (size_t)s >= ent.size()) return false; const Entry& e = ent[s]; file = e.file; pid = e.pid; vw = e.vw; vh = e.vh; fmt = e.fmt; filt = e.filt; return true; }
#endif

// The picture memory of the console, divided by the port itself (space.h). Without it (compatible pictures) every picture is a normal one of vitaGL. The Linux program only keeps the books, so that the tests go through the same decisions
static Space space; static std::vector<std::pair<uint32_t, uint8_t*>> blocks; static int idleAt = -1; int g_texFull; // how often there was no place for a picture that was needed at once
void tex_area(void* p, size_t n) { const size_t skip = -(uintptr_t)p & (Space::STEP - 1); if (n > 1 << 20) blocks.push_back({space.add((uint32_t)(n - skip)), (uint8_t*)p + skip}); } // palettes have to lie at multiples of 64
static bool still_read(int shown) { return shown > g_frame - 5 && shown >= idleAt; } // the graphics chip draws one or two pictures behind: what was shown in the last ones must stay as it is
void tex_idle() { // a scene is over: when the chip has finished, the memory of its pictures can be used at once
  if (!space.total) return;
#ifdef __vita__
  glFinish();
#endif
  idleAt = g_frame; for (Space::Piece& p : space.row) if (p.who == Space::NOBODY) p.ready = 0; }
static void drop_gl(Texture* t) { if (!t->gl) return; if (t->lies >= 0) { space.give((uint32_t)t->lies, still_read((int)t->shown) ? (int)t->shown + 5 : 0); t->lies = -1; } if (!t->rt) { texTotal -= t->bytes; auto i = std::find(live.begin(), live.end(), t); if (i != live.end()) { *i = live.back(); live.pop_back(); } } GLuint g = t->gl; glDeleteTextures(1, &g); t->gl = 0; t->bytes = 0; t->direct = nullptr; if (t->slot >= 0 && held[t->slot] == t) held[t->slot] = nullptr; }
void Texture::shrink() { drop_gl(this); pix = {}; } void RenderTex::shrink() { Texture::shrink(); if (fbo) { GLuint f = fbo; glDeleteFramebuffers(1, &f); fbo = 0; } if (rb) { GLuint r = rb; glDeleteRenderbuffers(1, &r); rb = 0; } } Texture::~Texture() { drop_gl(this); } RenderTex::~RenderTex() { RenderTex::shrink(); }
static void params(int filt, int u, int v) { glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, filt ? GL_LINEAR : GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, filt ? GL_LINEAR : GL_NEAREST); auto w = [](int m) { return m == 0 ? GL_REPEAT : m == 2 ? GL_MIRRORED_REPEAT : GL_CLAMP_TO_EDGE; }; glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, w(u)); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, w(v)); }
#ifdef __vita__ // vitaGL shows one-byte alpha pictures as white with that alpha, as needed
static void upload_a8(int w, int h, const uint8_t* s, int y0 = -1, int y1 = 0) { glPixelStorei(GL_UNPACK_ALIGNMENT, 1); if (y0 < 0) { glTexImage2D(GL_TEXTURE_2D, 0, GL_ALPHA, w, h, 0, GL_ALPHA, GL_UNSIGNED_BYTE, s); return; } // glTexSubImage2D would read the whole picture back from the slow graphics memory first, every time (1 MB, longer than a picture on the screen lasts)
  uint8_t* d = (uint8_t*)vglGetTexDataPointer(GL_TEXTURE_2D); size_t row = (size_t)(w + 7) & ~(size_t)7; for (int y = y0; d && y < y1; y++) memcpy(d + row * y, s + (size_t)w * y, (size_t)w); }
#else
static void upload_a8(int w, int h, const uint8_t* s, int y0 = -1, int y1 = 0) { bool part = y0 >= 0; if (!part) { y0 = 0; y1 = h; } s += (size_t)y0 * w; std::vector<uint8_t> la((size_t)w * (y1 - y0) * 2); for (size_t i = 0; i < la.size() / 2; i++) { la[i * 2] = 255; la[i * 2 + 1] = s[i]; } glPixelStorei(GL_UNPACK_ALIGNMENT, 1); if (part) glTexSubImage2D(GL_TEXTURE_2D, 0, 0, y0, w, y1 - y0, GL_LUMINANCE_ALPHA, GL_UNSIGNED_BYTE, la.data()); else glTexImage2D(GL_TEXTURE_2D, 0, GL_LUMINANCE_ALPHA, w, h, 0, GL_LUMINANCE_ALPHA, GL_UNSIGNED_BYTE, la.data()); }
#endif
void tex_cpu(Texture* t) { L(t); if (!t->pix.empty() || t->slot < 0) return; const Entry& e = ent[t->slot]; if (e.fmt != F_A8) return; static Desk z; std::vector<uint8_t> d(e.size); fetch(t->slot, d.data(), pf, z); drop_gl(t); t->pix.swap(d); t->pw = e.vw; t->ph = e.vh; t->alpha8 = t->dyn = t->pixDirty = true; t->dy0 = 0; t->dy1 = 1 << 30; }
static void upload(const Entry& e, const uint8_t* d) {
  if (e.fmt == F_A8) { upload_a8(e.vw, e.vh, d); return; } if (e.fmt == F_RGBA) { glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, e.vw, e.vh, 0, GL_RGBA, GL_UNSIGNED_BYTE, d); return; }
#ifdef __vita__
  if (!g_texPlain) { glCompressedTexImage2D(GL_TEXTURE_2D, 0, e.fmt == F_P8 ? GL_PALETTE8_RGBA8_OES : GL_PALETTE4_RGBA8_OES, e.vw, e.vh, 0, gl_size(e), d); return; }
#endif
  std::unique_ptr<uint8_t[]> full; if (!g_texPlain) { full.reset(new uint8_t[full_size(e)]); full_colours(e, d, (uint32_t*)full.get()); d = full.get(); } const int k = halved(e); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, (e.vw + k) >> k, (e.vh + k) >> k, 0, GL_RGBA, GL_UNSIGNED_BYTE, d); }
#ifdef __vita__
static bool direct(const Entry& e) { return !g_texPlain || e.fmt == F_A8 || e.fmt == F_RGBA; } // the background thread can write it to the graphics memory as it is
#else
static bool direct(const Entry&) { return false; }
#endif
static void forget_early(int slot) { early.erase(std::remove(early.begin(), early.end(), slot), early.end()); } // slot is in the list once at most
#ifndef __vita__
// tests: a clock for the background thread as slow as on the console. LOADER=<unpacking, MB a second>,<card, MB a second>. How long the PC takes says nothing, so this counts which pictures would not have been ready there when they are first shown, and how long the main thread would have waited for them
static double clockRate[2]; static const bool clockOn = getenv("LOADER") && sscanf(getenv("LOADER"), "%lf,%lf", &clockRate[0], &clockRate[1]) == 2; static std::deque<int> clockQ[2]; static std::unordered_map<int, double> clockLeft; static int64_t clockKept; static double clockSum, clockOwes; // milliseconds of work left for each picture; how far the packed ones have been brought to memory
struct Late { int slot; double ms; std::string why; }; static std::vector<Late> lateNow; static std::string late_why(int s); int g_late[3]; double g_lateMs[3]; // pictures of the screen with late ones that were visible, the same behind black, single late ones; ms: sum, most in one visible picture, its number
static void clock_ask(int s, bool now, bool fresh = true) { if (!clockOn) return; const Entry& e = ent[s]; if (!clockLeft.count(s)) { if (!fresh) return; /* it is ready */ const bool card = (size_t)s < nGame && (int64_t)(e.off + e.csize) > std::max(clockKept, keptAt); clockLeft[s] = e.size / clockRate[0] / 1048.576 + (card ? 1 + e.csize / clockRate[1] / 1048.576 : 0); clockSum += e.size; } else if (!now) return; clockQ[now ? 0 : 1].push_back(s); }
static void clock_use(int s) { auto i = clockLeft.find(s); if (i == clockLeft.end()) return; lateNow.push_back({s, i->second, late_why(s)}); clockLeft.erase(i); }
static void wait_for(int slot); static bool due(int s) { return clockLeft.count(s); } // on the console it would still be on its way
static void clock_tick() { // once per picture, before anything is asked for
  static bool dark = true; if (!lateNow.empty()) { double ms = 0; for (auto& l : lateNow) ms += l.ms; g_late[2] += (int)lateNow.size(); if (dark || g_black) g_late[1]++; else { g_late[0]++; g_lateMs[0] += ms; if (ms > g_lateMs[1]) { g_lateMs[1] = ms; g_lateMs[2] = g_frame - 1; } } std::string t; for (size_t i = 0; i < lateNow.size() && i < 6; i++) { const Entry& e = ent[lateNow[i].slot]; t += " #" + std::to_string(lateNow[i].slot) + " " + std::to_string(e.vw) + "x" + std::to_string(e.vh) + "/" + std::to_string(e.z & 15) + " " + std::to_string((int)(lateNow[i].ms * 10) / 10.).substr(0, 5) + lateNow[i].why; } LOG("[late] frame %d%s: %d pictures, %.1f ms:%s", g_frame - 1, dark || g_black ? " (dark)" : "", (int)lateNow.size(), ms, t.c_str()); lateNow.clear(); } dark = g_black > 0; // what the first picture after a black one waits for only makes the darkness longer
  double b = 1000 / 60. - clockOwes; for (auto& q : clockQ) while (b > 0 && !q.empty()) { auto i = clockLeft.find(q.front()); if (i == clockLeft.end()) { q.pop_front(); continue; } double n = std::min(b, i->second); i->second -= n; b -= n; if (i->second <= 0) { const int s = q.front(); clockLeft.erase(i); q.pop_front(); int st; { Lock l(mx); st = jobs[(size_t)s].state; } if (st) wait_for(s); } } // done there means done here too
  if (clockOn) { clockKept = std::max(clockKept, keptAt); while (b > 0 && clockKept < keptEnd) { clockKept += 64 << 10; b -= 62.5 / clockRate[1]; } } clockOwes = std::max(0., -b); } // a piece that was begun is read to its end
#else
static void clock_ask(int, bool, bool = true) {} static void clock_use(int) {} static void clock_tick() {} static bool due(int) { return false; }
#endif
static void drop_job(int s) { Job& j = jobs[s]; const uint32_t n = room_for(ent[s]); if (!j.px) earlyBytes -= ent[s].size; if (j.at >= 0) { space.give((uint32_t)j.at, 0); j.at = -1; texTotal -= n; } if (j.gl) { glDeleteTextures(1, &j.gl); j.gl = 0; texTotal -= n; } if (j.d) { j.d.reset(); used_up(s); } j.pal = j.px = nullptr; j.state = 0; forget_early(s);
#ifndef __vita__
  clockLeft.erase(s);
#endif
} // it is ready, but nobody has it
static bool drop_early(int before) { // drops the oldest picture that was asked for before that time and never used
  int best = -1; for (int s : early) if (jobs[s].asked < before && (best < 0 || jobs[s].asked < jobs[best].asked)) { Lock l(mx); if (jobs[s].state == 3 && !due(s)) best = s; } if (best < 0) return false; drop_job(best); return true; }
static bool ahead_less(); static bool room(size_t need, int before, bool must = false) { // makes room by dropping what was not used since then
  if (space.total) return true;
  while (texTotal + need > g_texBudget) { Texture* old = nullptr; for (Texture* t : live) if (!t->dyn && (int)t->used < before && (!old || t->used < old->used)) old = t; if (old) drop_gl(old); else if (!drop_early(before) && !(must && ahead_less())) return false; } return true; }
static void less(int from); static float later_worth(int k); static void leave(uint32_t i); static bool story; static std::vector<int> passed; enum { STAND = -2 }; static void stand_gone(int s); // see below
static int place(int slot, int before, bool must) { // a place in the picture memory, or -1. What was not used since "before" may go for it, the longer ago the rather; if it must be, also what is only kept ready for later
  const uint32_t need = Space::up(room_for(ent[slot])); size_t a = 0, b = 0; static int crowdAt = -1, crowd; static uint32_t strip = 0, none = 0, taken = 0; if (crowdAt != g_frame) { crowdAt = g_frame; crowd = 0; strip = 0; none = taken = UINT32_MAX; } if (!must && need >= none) return -1; // in this picture there was no room for less already
  // When a view jumps, a crowd of small pictures comes at once, the squares of the surroundings. Looking for a place takes far longer than using it, so from the third on a strip for sixteen is cleared, and the next ones lie down side by side
  uint32_t wide = need <= 72u << 10 && ++crowd > 2 ? need * 16 : need; if (wide > need && strip) { const size_t r = space.find(strip); const Space::Piece& p = space.row[r]; if (p.at == strip && p.who == Space::NOBODY && p.ready <= g_frame && p.size >= need) { strip += need; return (int)space.take(r, r, need, slot); } }
  auto free_one = [&] { if (wide >= taken) return false; if (space.best(wide, g_frame, [](const Space::Piece&) { return -1.f; }, a, b)) return true; taken = wide; /* nothing of that size is free in this picture */ return false; }; auto old_ones = [&] { // usually something is free
    Lock l(mx); return space.best(wide, g_frame, [&](const Space::Piece& p) { int last; if (p.who >= 0 && drawn[(size_t)p.who] == g_frame) return -1.f; if (const Texture* t = (const Texture*)p.by) { if (still_read((int)t->shown)) return -1.f; last = (int)t->used; } else { if (jobs[p.who].state != 3 || due(p.who)) return -1.f; last = jobs[p.who].asked; }
          return last < before ? (float)p.size * (.1f + 54.f / (float)std::max(60, g_frame - last)) : must && later[p.who] >= 0 ? (float)p.size * later_worth(later[p.who]) : must && later[p.who] == STAND ? (float)p.size * 6 : -1.f; }, a, b); };
  while (!free_one() && !old_ones()) { if (wide == need) { if (!must) none = need; return -1; } wide = need; crowd = -10000; }
  int cut = -1; for (size_t i = a; i <= b; i++) { const int s = space.row[i].who; if (s < 0) continue; if (later[s] == STAND) stand_gone(s); if (later[s] >= 0) { if (story && passed[later[s]] > 0) leave((uint32_t)later[s]); else if (cut < 0 || later[s] < cut) cut = later[s]; } if (space.row[i].by) drop_gl((Texture*)space.row[i].by); else drop_job(s); } if (cut >= 0) less(cut); const uint32_t at = space.take(a, b, need, slot); if (wide > need) strip = at + need; return (int)at; }
#ifdef __vita__
static GLuint record(const Entry& e, uint8_t* pal, uint8_t* px) { // vitaGL makes a tiny picture of the same kind, whose description is then pointed to the real one
  GLuint g; glGenTextures(1, &g); glBindTexture(GL_TEXTURE_2D, g); if (pal) glCompressedTexImage2D(GL_TEXTURE_2D, 0, e.fmt == F_P8 ? GL_PALETTE8_RGBA8_OES : GL_PALETTE4_RGBA8_OES, 8, 8, 0, e.fmt == F_P8 ? 1024 + 64 : 64 + 32, nullptr); else { GLenum k = e.fmt == F_A8 ? GL_ALPHA : GL_RGBA; glTexImage2D(GL_TEXTURE_2D, 0, k, 8, 8, 0, k, GL_UNSIGNED_BYTE, nullptr); } params(e.filt, e.wrap, e.wrap);
  SceGxmTexture* x = vglGetGxmTexture(GL_TEXTURE_2D); int r = x ? 0 : -1; if (x) { r |= sceGxmTextureSetData(x, px); r |= sceGxmTextureSetWidth(x, e.vw); r |= sceGxmTextureSetHeight(x, e.vh); if (pal) r |= sceGxmTextureSetPalette(x, pal); } if (r < 0) LOG("a picture of %d x %d can't be shown (%08x)", e.vw, e.vh, r); return g; }
static uint8_t* real(int at) { uint8_t* p = nullptr; for (auto& b : blocks) if ((uint32_t)at >= b.first) p = b.second + ((uint32_t)at - b.first); return p; }
#endif
int g_texAsked; // how often a place in the memory was looked for: that is the part of asking that takes time
static bool ask(int slot, bool now, bool fit = false) { // main thread only; false: no room for it now. fit: a better size of something that is on the screen
  Job& j = jobs[slot]; { Lock l(mx); if (j.state) { j.asked = g_frame; /* also when it lies there from before: the next request must not throw it out */ if (now) { clock_ask(slot, true, false); if (j.state == 1 && !j.urgent) { j.urgent = true; urgent.push_back(slot); } } return true; } } // nobody else touches a job in state 0
  g_texAsked++; const Entry& e = ent[slot]; if (space.total) { j.at = place(slot, now ? g_frame - 1 : fit ? g_frame - 3 : g_frame - 60, now || fit); if (j.at < 0) { if (!now) return false; if (g_texFull++ < 20) LOG("[pictures] no place for %d x %d, %u KB are free", e.vw, e.vh, (unsigned)(space.free_bytes() >> 10)); } }
  else if (!now && (!direct(e) && earlyBytes + e.size > 24 << 20 || !room(room_for(e), g_frame - 60))) return false; // in advance only what doesn't push out anything from the last second
  if (j.at >= 0) texTotal += room_for(e);
#ifdef __vita__
  if (j.at >= 0) { uint8_t* p = real(j.at); j.pal = e.fmt == F_P8 || e.fmt == F_P4 ? p : nullptr; j.px = p + (e.fmt == F_P8 ? 1024 : e.fmt == F_P4 ? 64 : 0); }
  else if (direct(e)) { bool pal = e.fmt == F_P8 || e.fmt == F_P4; room(room_for(e), g_frame - 1, now); glGenTextures(1, &j.gl); glBindTexture(GL_TEXTURE_2D, j.gl); params(e.filt, e.wrap, e.wrap); if (pal) glCompressedTexImage2D(GL_TEXTURE_2D, 0, e.fmt == F_P8 ? GL_PALETTE8_RGBA8_OES : GL_PALETTE4_RGBA8_OES, e.vw, e.vh, 0, gl_size(e), nullptr); else { GLenum k = e.fmt == F_A8 ? GL_ALPHA : GL_RGBA; glTexImage2D(GL_TEXTURE_2D, 0, k, e.vw, e.vh, 0, k, GL_UNSIGNED_BYTE, nullptr); } j.pal = pal ? (uint8_t*)vglGetTexPaletteDataPointer(GL_TEXTURE_2D) : nullptr; j.px = (uint8_t*)vglGetTexDataPointer(GL_TEXTURE_2D); if ((pal && !j.pal) || !j.px) { LOG("no graphics memory for a picture of %d x %d", e.vw, e.vh); glDeleteTextures(1, &j.gl); j.gl = 0; j.pal = j.px = nullptr; } else texTotal += room_for(e); }
#endif
  if (!j.px) earlyBytes += e.size; waiting += (int)e.size; early.push_back(slot); clock_ask(slot, now); j.asked = g_frame; j.urgent = now; { Lock l(mx); j.state = 1; (now ? urgent : soon).push_back(slot); } sem.post(); return true; }
static void wait_for(int slot) { // the background thread works on the same list; while it has this one, the main thread takes others that are needed now
  Job& j = jobs[slot]; { Lock l(mx); if (j.state == 3) return; } static Desk t; double a = real_now(); for (;;) { bool mine = false; { Lock l(mx); if (j.state == 3) break; if (j.state == 1) { j.state = 2; mine = true; } } int s = mine ? slot : take(false); if (s >= 0) work(s, pf, t); else nap(); } g_texWait += real_now() - a; g_texWaits++; }

// What a place or a story shows, in the order of its appearance: recorded in test runs of the whole game (numbers only). The next part of it is always in the graphics memory before it is needed, because the sheets of an animated figure take longer to unpack than a picture stays on the screen.
struct Place { uint32_t key, at, n, textAt, texts; }; static std::vector<Place> places; static std::vector<uint16_t> seq; static std::vector<uint32_t> marks; static uint32_t textNow; static bool byText; /* marks: for every text of a story its checksum (16 bits) and the first picture in the list that comes with it or later */ static Place scene_{}, cur{}; static uint32_t pos, front, next_; static size_t ahead; enum { DONE = -1 }; // cur: the running list; pos to next_: what is kept ready of it, and its size. passed, for each of the list: 0 still to come, DONE it turned up or is given up, otherwise when the story showed something behind it
static size_t onScreen; static size_t most() { return !story ? 72u << 20 : !space.total ? 44u << 20 : std::min<size_t>(88u << 20, std::max<size_t>(40u << 20, space.total - std::min<size_t>(space.total, onScreen + (24u << 20)))); }
// Far ahead in a story the smallest useful version of each larger picture is kept: if one is needed before it has come in, or there is no room for all of a scene while the last one is still on the screen, its stand-in is shown for some moments instead of holding up the game
static std::vector<std::pair<uint32_t, int>> stand; static uint32_t far_; static size_t standing; static int stand_for(int s) { if ((size_t)s >= nGame || room_for(ent[s]) < 256 << 10) return -1; const int f = pack_first(s), n = versions(f), v = s - f, j = std::min(n, v + 3); return j > v ? f + j : -1; }
static int far_for(int s) { const int k = stand_for(s); return k >= 0 || (size_t)s >= nGame || versions(pack_first(s)) || room_for(ent[s]) < 64 << 10 || room_for(ent[s]) > 1 << 20 ? k : s; } // what is kept far ahead: the stand-in, or a middle-sized picture that has none itself
static void stand_off(int s) { for (size_t i = 0; i < stand.size(); i++) if (stand[i].second == s) { stand[i] = stand.back(); stand.pop_back(); standing -= room_for(ent[s]); break; } later[s] = -1; }
static void stand_gone(int s) { stand_off(s); if (Texture* t = held[s]) t->used = t->shown; else jobs[s].asked = 0; }
static void stand_tick() { for (size_t i = stand.size(); i-- > 0;) { const int s = stand[i].second; if (passed[stand[i].first] == DONE) stand_gone(s); else if (Texture* t = held[s]) t->used = (uint32_t)g_frame; else jobs[s].asked = g_frame; } far_ = std::max(far_, pos);
  for (int k = 0; k < 8 && far_ < cur.n && standing < 10 << 20 && waiting < (front ? 3 << 20 : 1);) { const int s = passed[far_] == DONE ? -1 : far_for(seq[cur.at + far_]); if (s >= 0 && later[s] == -1) { if (!held[s] && !ask(s, false)) return; k++; stand.push_back({far_, s}); standing += room_for(ent[s]); later[s] = STAND; } far_++; } }
static void leave(uint32_t i) { const int s = seq[cur.at + i]; if (passed[i] == DONE) return; passed[i] = DONE; if (i >= next_) return; ahead -= room_for(ent[s]); later[s] = -1; for (uint32_t k = i + 1; k < next_; k++) if (seq[cur.at + k] == s && passed[k] != DONE) { later[s] = (int)k; break; } } // this one of the list is no longer waited for
enum { OWN = 0xF000 }; // from this number on: pictures of the port
bool ahead_open(const std::string& file) {
  DataFile f; uint32_t h[7]; if (!f.open(file) || !f.read(0, h, 28) || h[0] != 0x4e58544e || h[1] != 3) return false; uint32_t c = 0; for (size_t i = 0; i < nGame; i++) c = c * 31 + (uint32_t)ent[i].pid + ent[i].file; if (h[2] != nGame || h[3] != c) { LOG("the list of the pictures' order belongs to other data"); return false; }
  places.resize(h[4]); seq.resize(h[5]); marks.resize(h[6]); const int64_t a = 28 + (int64_t)places.size() * (int64_t)sizeof(Place), b = a + (int64_t)seq.size() * 2; if (!f.read(28, places.data(), places.size() * sizeof(Place)) || !f.read(a, seq.data(), seq.size() * 2) || !f.read(b, marks.data(), marks.size() * 4)) { places.clear(); return false; } for (uint16_t& s : seq) { if (s >= OWN) { const size_t k = s - OWN; s = (uint16_t)(k < ownAt.size() && ownAt[k] >= 0 ? nGame + (size_t)ownAt[k] : 0); } else if (s >= nGame) s = 0; } return true; }
static bool ahead_less() { // the picture memory is full of things that are on the screen: the last one that waits for later has to go
  while (next_ > pos) { int s = seq[cur.at + --next_]; if (story && passed[next_] == DONE) continue; ahead -= room_for(ent[s]); if (drawn[(size_t)s] == g_frame) continue; if (Texture* t = held[s]) { if ((int)t->shown < g_frame - 1) { drop_gl(t); return true; } continue; } Job& j = jobs[s]; { Lock l(mx); if (j.state != 3 || due(s)) continue; } j.asked = -1; if (drop_early(0)) return true; } return false; }
static int restTill; static float later_worth(int k) { return story && passed[k] > 0 ? 1.5f : 4 - 2 * (float)k / (float)std::max(1u, cur.n); } // the first ones in the list are needed most often or soonest
static void less(int from) { for (uint32_t i = (uint32_t)from; i < next_; i++) { const int s = seq[cur.at + i]; if (passed[i] == DONE) continue; later[s] = -1; ahead -= room_for(ent[s]); if (Texture* t = held[s]) t->used = t->shown; else jobs[s].asked = 0; } if (next_ > (uint32_t)from) next_ = (uint32_t)from; restTill = g_frame + 60; } // from here on the list is no longer kept ready
#ifndef __vita__
static std::string late_why(int s) { // for the tests: at which place of the running list it stands, what is kept ready, and how long ago it was asked for
  int k = -1; for (uint32_t i = 0; i < cur.n; i++) if (seq[cur.at + i] == s) { k = (int)i; break; } if (k < 0) { int f = pack_first(s); for (uint32_t i = 0; i < cur.n; i++) if (pack_first(seq[cur.at + i]) == f) { k = (int)i; break; } return "(" + std::string(k < 0 ? "unknown" : "other size at " + std::to_string(k)) + ")"; } return "(" + std::to_string(k) + " of " + std::to_string(pos) + "-" + std::to_string(next_) + "/" + std::to_string(cur.n) + " " + std::to_string(ahead >> 20) + "MB " + std::to_string(g_frame - jobs[s].asked) + (g_frame < restTill ? " rest" : "") + ")"; }
double tex_clock_sum() { return clockSum; }
#endif
static void list_start(const Place& p, bool st) { less((int)pos); /* what the last list kept ready may go now */ cur = p; story = st; pos = front = next_ = 0; ahead = 0; restTill = 0; textNow = 0; byText = false; passed.assign(p.n, 0); while (!stand.empty()) stand_gone(stand.back().second); far_ = 0; }
static bool inPhone; void tex_phone(bool open) { // it lies over a place and has a list of its own
  if (open) { if (!story) tex_place("phone"); return; } if (!inPhone) return; inPhone = false;
#ifndef __vita__
  if (FILE* f = order_file()) fprintf(f, "over\n");
#endif
  list_start(scene_, false); }
void tex_place(const std::string& name) { // called when a scene or a story begins, or the phone is taken out
#ifndef __vita__
  if (FILE* f = order_file()) fprintf(f, "place %08x %s\n", crc(name), name.c_str());
#endif
  static std::string where; const bool sc = !name.compare(0, 6, "scene "), room = sc || name == "phone"; inPhone = name == "phone"; if (sc) { scene_ = {}; where = "@" + name.substr(6); } // a story can look different in another scene
  for (uint32_t k : {sc ? 0 : crc(name + where), crc(name)}) for (Place& p : places) if (p.key == k && p.at + p.n <= seq.size() && p.textAt + p.texts <= marks.size()) { if (sc) scene_ = p; list_start(p, !room); return; } if (sc) list_start(scene_, false); }
void tex_story_over() {
#ifndef __vita__
  if (FILE* f = order_file()) fprintf(f, "over\n");
#endif
  if (story) list_start(scene_, false); } // ended, also before its last picture
static void went_past(uint32_t q) { for (uint32_t i = front; i < q; i++) if (!passed[i]) passed[i] = g_frame; for (uint32_t i = next_; i + 24 < q; i++) passed[i] = DONE; } // the last ones may still come for a while; what lies further back was too fast to be loaded
static void turned_up(int slot) { // a story moves on in its list, but not strictly in that order: what was passed is still expected for a while. In a place the player decides what comes next: there all of it is kept, the most frequent things first
  if (!story || !cur.n) return; static std::vector<int> when; if (when.size() < ent.size()) when.assign(ent.size(), -1); if (when[(size_t)slot] == g_frame) return; when[(size_t)slot] = g_frame;
  const int f = pack_first(slot); uint32_t q = pos; auto next = [&](uint32_t to, bool same) { while (q < to && (passed[q] == DONE || (same ? seq[cur.at + q] != slot : pack_first(seq[cur.at + q]) != f))) q++; return q < to; }; // in this size, or in another one
  if (!next(next_, true)) { q = pos; if (!next(next_, false)) { for (uint32_t i = 0; i < next_; i++) if (pack_first(seq[cur.at + i]) == f) return; q = next_; if (!next(cur.n, false)) return; } }
  if (byText) { if (q < std::min<uint32_t>(cur.n, textNow + 3 < cur.texts ? marks[cur.textAt + textNow + 3] & 0xffff : cur.n)) leave(q); return; } /* one that is listed much later is meant for then */ went_past(q); leave(q); front = std::max(front, q + 1); if (front >= cur.n) list_start(scene_, false); }
void tex_line(const std::string& s) { // a story shows its next text: that tells for sure how far its list has come
#ifndef __vita__
  if (FILE* f = order_file()) fprintf(f, "line %08x\n", crc(s));
#endif
  if (!story || !cur.texts) return; const uint32_t c = crc(s) & 0xffff, *m = &marks[cur.textAt]; uint32_t k = textNow; while (k < cur.texts && m[k] >> 16 != c) k++; bool back = k == cur.texts; if (back) { k = 0; while (k < cur.texts && m[k] >> 16 != c) k++; if (k == cur.texts) return; }
  const uint32_t q = std::min(m[k] & 0xffff, cur.n); byText = true; textNow = k + 1; if (back) { /* it begins again somewhere */ less((int)pos); restTill = 0; pos = front = next_ = q; std::fill(passed.begin() + q, passed.end(), 0); while (!stand.empty()) stand_gone(stand.back().second); far_ = q; ahead = 0; return; } went_past(q); front = std::max(front, q); }
static size_t asked, fitted; static int noRoom, fits; bool tex_ahead_busy() { return !space.total && asked > 256 << 10; } // vitaGL would clear the memory of every new picture, 1 MB takes over a millisecond: so without the own memory not many at once, and nothing else ahead in the same picture
void l2d_expect(int slot); static void ahead_tick() {
  if (story) { for (uint32_t i = pos; i < front; i++) if (passed[i] > 0 && passed[i] < g_frame - 600) leave(i); while (pos < front && passed[pos] == DONE) pos++; next_ = std::max(next_, pos); if (space.total) stand_tick(); if (!(g_frame & 7)) { onScreen = 0; for (Texture* t : live) if (!t->rt && (int)t->shown > g_frame - 60) onScreen += t->bytes; } }
  for (uint32_t i = pos; i < next_; i++) { int s = seq[cur.at + i]; if (story && passed[i] == DONE) continue; if (Texture* t = held[s]) t->used = (uint32_t)g_frame; else jobs[s].asked = g_frame; } // what is kept ready is not old
#ifndef __vita__
  static const int say = getenv("AHEADLOG") ? atoi(getenv("AHEADLOG")) : 0; if (say && !(g_frame % say)) { size_t old = 0, old2 = 0; for (Texture* t : live) if (!t->rt && (int)t->shown <= g_frame - 60 && (int)t->used <= g_frame - 60) old += t->bytes; else if (!t->rt && (int)t->shown <= g_frame - 60) old2 += t->bytes; uint32_t hole = 0; for (Space::Piece& p : space.row) if (p.who == Space::NOBODY) hole = std::max(hole, p.size); LOG("[ahead] frame %d: list %u-%u-%u of %u, %.1f of %.1f MB ready, waiting %.1f; on the screen %.1f, old %.1f, kept %.1f, in all %.1f, free %.1f (largest %.1f)%s; clock %d + %d jobs", g_frame, pos, front, next_, cur.n, (double)ahead / 1048576, (double)most() / 1048576, (double)waiting / 1048576, (double)onScreen / 1048576, (double)old / 1048576, (double)old2 / 1048576, (double)texTotal / 1048576, (double)space.free_bytes() / 1048576, hole / 1048576., g_frame < restTill ? " rests" : "", (int)clockQ[0].size(), (int)clockQ[1].size()); }
#endif
  asked = fitted; fitted = 0; fits = 0; if (g_frame < restTill) return; for (int k = 0; k < 4 && next_ < cur.n && ahead < most() && (space.total ? waiting < 3 << 20 : asked < 1 << 20); k++) { int s = seq[cur.at + next_]; if (story && passed[next_] == DONE) { next_++; k--; continue; } if (Texture* t = held[s]) t->used = (uint32_t)g_frame; else { const uint32_t end = next_; if (!ask(s, false)) { restTill = g_frame + 15; return; } if (next_ != end) return; /* something of the list had to go for it */ asked += room_for(ent[s]); } if (later[s] == STAND) stand_off(s); ahead += room_for(ent[s]); later[s] = (int)next_++; l2d_expect(s); } }

void tex_letter(Texture* t, int x, int y, int w, int h) { // letters lie where nothing was before, so it doesn't matter that the chip may still be drawing with the rest of the sheet
  if (t->direct && !t->pixDirty) { size_t row = (size_t)(t->pw + 7) & ~(size_t)7; for (int i = y; i < y + h; i++) memcpy(t->direct + row * i + x, &t->pix[(size_t)i * t->pw + x], (size_t)w); return; }
  t->dy0 = t->pixDirty ? std::min(t->dy0, y) : y; t->dy1 = t->pixDirty ? std::max(t->dy1, y + h) : y + h; if (!t->pixDirty) t->added = true; t->pixDirty = true; }
#ifndef __vita__
void tex_seen(Texture* t) { if (!t || t->rt || t->dyn) return; L(t); if (t->slot < 0) return; static std::unordered_map<int, int> last; auto i = last.find(t->slot); if (i == last.end() || i->second < g_frame - 90) if (FILE* f = order_file()) fprintf(f, "%d %d\n", t->slot, g_frame); last[t->slot] = g_frame; }
#endif
// What the player can look at from different distances is stored in several sizes, each about two thirds of the one before: shown much smaller than it is, a picture would break up into dots.
// The version for a size on the screen has at least as many pixels as the screen, and less than one and a half times as many. Until it has come in, the nearest one that is there takes its place; it is more urgent than what is only kept ready for later
static int paintedAt = -9; // the last picture of the screen that showed something
#ifndef __vita__
static int softNow; static size_t softMB; int g_soft[4]; // tests: pictures of the screen on which something was shown much too small, the longest run of them, where that ended; the present run
static void soft_tick() { if (softNow) { g_soft[0]++; if (++g_soft[3] > g_soft[1]) { g_soft[1] = g_soft[3]; g_soft[2] = g_frame - 1; } if (clockOn) LOG("[soft] frame %d: %d pictures, %.1f MB still to come", g_frame - 1, softNow, (double)softMB / 1048576); } else g_soft[3] = 0; softNow = 0; softMB = 0; }
#endif
static std::vector<int> wishes; // better sizes of what is on the screen. They are only asked for when all pictures of this frame are known: to make room for them, nothing may go that is about to be drawn
void tex_wishes() { for (int s : wishes) { { Lock l(mx); if (jobs[(size_t)s].state) continue; } if (held[(size_t)s] || noRoom == g_frame || !(space.total ? waiting < 6 << 20 && fits < 8 : fitted < 1 << 20)) continue; fits++; const size_t z = room_for(ent[(size_t)s]); if (room(z, g_frame - 3, true) && ask(s, false, true)) fitted += z; else noRoom = g_frame; } wishes.clear(); }
static Texture* version_of(Texture* t, float fine) { // fine < 0: the largest
  int s = t->slot; if (s < 0 || (size_t)s >= nGame) return t; if (t->smaller < 0) t->smaller = (int8_t)versions(s);
  const int n = t->smaller; if (!n) return t; static std::vector<Texture*> made; if (made.empty()) made.resize(nGame); auto rate = [](const Entry& e) { return std::max((float)e.vw / e.cw, (float)e.vh / e.ch) / (halved(e) ? 2 : 1); };
  auto at = [&](int i) { if (!i) return t; Texture*& p = made[(size_t)(s + i)]; if (!p) { p = new Texture; p->name = t->name; p->slot = s + i; p->smaller = 0; pack_size(s + i, p->w, p->h); pack_part(s + i, p->part); p->wrapU = t->wrapU; p->wrapV = t->wrapV; p->filter = t->filter; adopt(p, C_Texture2D, &TI_UnityEngine_Texture2D); } return p; };
  int i = 0; while (i < n && fine > 0 && fine * rate(ent[s + i + 1]) >= 1) i++; t->level = (int8_t)i; Texture* w = at(i); auto state = [&](int k) { if (due(s + k)) return 1; Lock l(mx); return (int)jobs[(size_t)(s + k)].state; }; const int now = state(i); if (w->gl || now == 3) return w; if (now) jobs[(size_t)(s + i)].asked = g_frame; /* on its way: it must not count as old before it has ever been shown */
  for (int d = 1; d <= n; d++) for (int k : {i - d, i + d}) if (k >= 0 && k <= n && (at(k)->gl || state(k) == 3)) { if (!now) wishes.push_back(s + i);
#ifndef __vita__
    if (k >= i + 2) { softNow++; softMB += room_for(ent[s + i]); }
#endif
    return at(k); }
  const int k = stand_for(s + i); if (k < 0 || paintedAt != g_frame - 1) return w;
#ifndef __vita__
  softNow++; softMB += room_for(ent[s + i]);
#endif
  return at(k - s); } // nothing of it is there. After a black picture everything is waited for, that only makes the darkness a little longer; but what is in motion must not stop
Texture* tex_fit(Texture* t, float fine) { if (!t || t->rt || t->dyn) return t; L(t); return version_of(t, fine); }
Texture* tex_now(Texture* t) { return !t || t->rt || t->dyn || t->gl ? t : version_of(L(t), -1); } // a picture of the interface: always the largest, unless it is still on its way
void tex_painted(bool black) { if (!black) paintedAt = g_frame; }
void tex_mark(Texture* t) { // it is drawn in this picture: whatever has to make room now, it isn't this one
  if (!t || t->rt || t->dyn) return; L(t); if (t->slot < 0) return; drawn[(size_t)t->slot] = g_frame; if (t->gl) { if ((int)t->shown < g_frame - 90) turned_up(t->slot); t->used = (uint32_t)g_frame; return; } Job& j = jobs[t->slot]; { Lock l(mx); if (!j.state) return; } j.asked = g_frame; turned_up(t->slot); }
void tex_behind(Texture* t) { if (!t || t->rt || t->dyn) return; L(t); if (t->gl) t->used = t->shown = (uint32_t)g_frame; else if (t->slot >= 0) ask(t->slot, false); } // hidden behind something now: it stays, or comes in without haste
void tex_soon(Texture* t, const Texture* like) { // an animation shows it next, in the same size as the present one
  if (!t || t->rt || t->dyn) return; L(t); if (t->slot < 0) return; const int s = t->slot + std::min(versions(t->slot), like ? (int)like->level : 0); if (Texture* h = held[(size_t)s]) h->used = (uint32_t)g_frame; else if (ask(s, false)) jobs[(size_t)s].asked = g_frame; }
bool tex_there(Texture* t) { if (t->gl) return true; const int s = t->slot; if (s < 0 || due(s)) return false; Lock l(mx); return jobs[(size_t)s].state == 3; } // it can be drawn without waiting
bool tex_dark() { return paintedAt != g_frame - 1; } // nothing was to be seen in the last picture: now everything is waited for
void tex_need(Texture* t) { if (!t || t->gl || t->rt || t->dyn) return; L(t); if (t->slot >= 0) ask(t->slot, true); } // it will be drawn in this frame
void tex_same(Texture* t) { if (t && t->gl) t->used = t->shown = (uint32_t)g_frame; }
void tex_rows(Texture* t, const uint8_t* rgb, int y, int n) { // an opaque picture made at run time that comes a few rows at a time (y: the first of them, from the top). They go straight to their place, so nothing may show it meanwhile
  n = std::min(n, t->ph - y); const int w = t->pw; if (n <= 0) return; if (!t->gl) { GLuint g; glGenTextures(1, &g); glBindTexture(GL_TEXTURE_2D, g); params(t->filter, t->wrapU, t->wrapV); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, t->ph, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); t->gl = g; t->bytes = (uint32_t)(w * t->ph * 4); texTotal += t->bytes; live.push_back(t);
#ifdef __vita__
    t->direct = (uint8_t*)vglGetTexDataPointer(GL_TEXTURE_2D);
#endif
  } t->rev = ++revs;
#ifdef __vita__
  const size_t row = (size_t)(w + 7) & ~(size_t)7; uint32_t* to = (uint32_t*)t->direct;
#else
  const size_t row = (size_t)w; static std::vector<uint32_t> b; b.resize(row * (size_t)n); uint32_t* to = b.data() - row * (size_t)(t->ph - y - n);
#endif
  rgb += (size_t)y * w * 3; for (int i = 0; i < n; i++) { uint32_t* o = to + row * (size_t)(t->ph - 1 - y - i); for (int x = 0; x < w; x++, rgb += 3) o[x] = rgb[0] | (uint32_t)rgb[1] << 8 | (uint32_t)rgb[2] << 16 | 0xff000000u; }
#ifndef __vita__
  glBindTexture(GL_TEXTURE_2D, t->gl); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, t->ph - y - n, w, n, GL_RGBA, GL_UNSIGNED_BYTE, b.data());
#endif
}
// the GL name of a picture; 0 when there is nothing to show
uint32_t tex_gl(Texture* t) {
  if (!t) return 0; L(t); bool back = (int)t->shown < g_frame - 90; t->used = t->shown = (uint32_t)g_frame; if (t->rt) return t->gl; GLuint g = t->gl;
  if (t->dyn) { if (!t->pixDirty && g) return g; if (t->pix.empty()) return 0; t->pixDirty = false; if (!t->added) t->rev = ++revs; t->added = false; if (!g) { glGenTextures(1, &g); t->gl = g; live.push_back(t); } glBindTexture(GL_TEXTURE_2D, g); params(t->filter, t->wrapU, t->wrapV); uint32_t sz = (uint32_t)(t->pw * t->ph * (t->alpha8 ? (int)A8 : 4)); 
#ifndef __vita__
    if (getenv("TEXLOG")) LOG("[tex] %d: %s %d x %d, rows %d to %d", g_frame, t->name.c_str(), t->pw, t->ph, sz == t->bytes ? t->dy0 : 0, sz == t->bytes ? t->dy1 : t->ph);
#endif
    if (t->alpha8) { int a = std::max(0, t->dy0), b = std::min(t->ph, t->dy1); if (sz == t->bytes && b - a < t->ph) { if (b > a) upload_a8(t->pw, t->ph, t->pix.data(), a, b); } else upload_a8(t->pw, t->ph, t->pix.data()); t->dy0 = 1 << 30; t->dy1 = 0;
#ifdef __vita__
      t->direct = (uint8_t*)vglGetTexDataPointer(GL_TEXTURE_2D);
#endif
    } else { std::vector<uint8_t> m(t->pix); for (size_t i = 0; i + 3 < m.size(); i += 4) { unsigned a = m[i + 3]; if (a < 255) for (int k = 0; k < 3; k++) m[i + k] = (uint8_t)((m[i + k] * a + 127) / 255); } glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, t->pw, t->ph, 0, GL_RGBA, GL_UNSIGNED_BYTE, m.data()); } texTotal -= t->bytes; t->bytes = sz; texTotal += t->bytes; return g; }
  if (g) { if (back && t->slot >= 0) turned_up(t->slot); return g; } if (t->slot < 0) return 0; const int s = t->slot; const Entry& e = ent[s]; ask(s, true); clock_use(s); wait_for(s); Job& j = jobs[s]; uint32_t sz = room_for(e);
#ifdef __vita__
  if (j.at >= 0) g = record(e, j.pal, j.px); else
#endif
  if (j.gl) { g = j.gl; j.gl = 0; } else { earlyBytes -= e.size; room(sz, g_frame - 1, true); glGenTextures(1, &g); glBindTexture(GL_TEXTURE_2D, g); params(e.filt, e.wrap, e.wrap); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); upload(e, j.d.get()); j.d.reset(); used_up(s); if (j.at < 0) texTotal += sz; }
  if (j.at >= 0) { space.row[space.find((uint32_t)j.at)].by = t; t->lies = j.at; j.at = -1; } j.pal = j.px = nullptr; j.state = 0; forget_early(s); held[s] = t; t->gl = g; t->bytes = sz; live.push_back(t); turned_up(s); return g; }
#ifndef __vita__
double g_texUse[4]; static void tex_count() { size_t n = 0; for (Texture* t : live) if ((int)t->shown >= g_frame - 2) n += t->bytes; if (n > g_texUse[0]) { g_texUse[0] = n; g_texUse[1] = g_frame; } g_texUse[2] = std::max(g_texUse[2], (double)texTotal); } // tests: most picture memory needed for one frame, and where
#else
static void tex_count() {}
#endif
#ifndef __vita__
void tex_list() { std::vector<Texture*> v; for (Texture* t : live) if (!t->rt && (int)t->shown > g_frame - 3) v.push_back(t); std::sort(v.begin(), v.end(), [](Texture* a, Texture* b) { return a->bytes > b->bytes; }); size_t n = 0; for (Texture* t : v) n += t->bytes; LOG("[list] frame %d: %d pictures, %.1f MB", g_frame, (int)v.size(), (double)n / 1048576); for (Texture* t : v) if (t->bytes > 100 << 10 && t->slot >= 0) { const Entry& e = ent[t->slot]; LOG("[list] %08x %lld version %d of %d: %d x %d kind %d, %.2f MB, of %d x %d", e.file, (long long)e.pid, e.z & 15, versions(pack_first(t->slot)) + 1, e.vw, e.vh, e.fmt, (double)t->bytes / 1048576, e.w, e.h); } } // tests: what lies on the screen now
#endif
static uint32_t worldAt; void tex_frame(bool world) { clock_tick(); if (world) worldAt = (uint32_t)g_frame; else for (Texture* t : live) if (!t->rt && t->shown + 2 > worldAt && t->shown <= worldAt) t->used = (uint32_t)g_frame; // the game comes back as it was: its pictures stay
 
#ifndef __vita__
  soft_tick();
#endif
  tex_count(); if (!space.total && texTotal > g_texBudget) room(0, g_frame - 1); if (g_frame % 64 == 0) drop_early(g_frame - 3600); ahead_tick(); } size_t tex_bytes() { return texTotal; } size_t tex_area_free() { return space.free_bytes(); }
