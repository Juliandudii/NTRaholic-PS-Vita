P='/home/user/ntraholic-vita-port/port/engine/'
s=open('/tmp/claude-0/s/686048721286/scratchpad/v2/new/tex_keep.cpp').read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one('// Pictures of the converted pack: found by data file and object id, read and unpacked by a background thread, dropped again when memory runs short.\n#include "gfx.h"\n#include "gl.h"\n#include "sys.h"\n',
'''// Pictures of the converted pack: found by data file and object id, read and unpacked by a background thread ahead of their use, dropped again when memory runs short.
#include "gfx.h"
#include "gl.h"
#include "sys.h"
#include "unlz4.h"
#include <atomic>
#include <deque>
''')
one("static std::vector<Entry> ent, own; static size_t nGame; static DataFile pf, portf; // the game's pictures first, then the port's own (port.pack)","static std::vector<Entry> ent, own; static size_t nGame; static DataFile pf, pfBg; /* the background thread has its own */ enum { SMALL = 50000 }; // the game's pictures first, then the port's own (port.pack)")
a=s.index('struct Job { uint8_t state = 0;'); b=s.index('static bool table(DataFile& f, const std::string& file, std::vector<Entry>& v)')
s=s[:a]+r'''// A picture on its way: asked for by the main thread (which also makes room in the graphics memory), read, unpacked and put there by the background thread, or by the main thread itself when it can't wait. state: 1 waiting, 2 being worked on, 3 ready; whoever sets 2 has the rest of it to itself
struct Job { uint8_t state = 0; bool urgent = false; int asked = 0; GLuint gl = 0; uint8_t *pal = nullptr, *px = nullptr; std::unique_ptr<uint8_t[]> d; }; static std::vector<Job> jobs; static std::deque<int> urgent, soon; static Mutex mx; static Sem sem;
static std::vector<Texture*> held; static std::vector<int> early; static size_t earlyBytes; // by picture: the texture that has it now; pictures that were asked for in advance and are not used yet, and the main memory they take
static uint32_t crc(const std::string& s) { uint32_t c = ~0u; for (unsigned char ch : s) { c ^= ch; for (int k = 0; k < 8; k++) c = c >> 1 ^ (c & 1 ? 0xEDB88320u : 0); } return ~c; }

// the many small pictures (nine of ten) stay in memory, still packed; they come first in the pack
static uint8_t* small; static int64_t smallAt, smallEnd; static std::atomic<int64_t> smallHave{0}; static std::vector<uint8_t> portMem; std::atomic<size_t> g_texRead{0}, g_texCard{0}; double g_texWait; int g_texWaits; // bytes unpacked; pictures read from the card; time the main thread had to spend on getting pictures, and how often
static bool small_ahead() { int64_t at = smallHave.load(std::memory_order_relaxed); if (!small || at >= smallEnd) return false; size_t n = (size_t)std::min<int64_t>(256 << 10, smallEnd - at); if (!pfBg.read(at, small + (at - smallAt), n)) return false; smallHave.store(at + (int64_t)n, std::memory_order_release); return true; }
static bool fetch(int slot, uint8_t* out, DataFile& f, std::vector<uint8_t>& t) { // out: room for e.size bytes
  const Entry& e = ent[slot]; const uint8_t* s; g_texRead += e.csize; if ((size_t)slot >= nGame) { if (e.off + e.csize > portMem.size()) return false; s = portMem.data() + e.off; } else if (small && (int64_t)e.off >= smallAt && (int64_t)(e.off + e.csize) <= smallHave.load(std::memory_order_acquire)) s = small + ((int64_t)e.off - smallAt); else { t.resize(e.csize); g_texCard++; if (!f.read((int64_t)e.off, t.data(), e.csize)) { LOG("picture pack: short read"); return false; } s = t.data(); }
  if (unlz4(s, e.csize, out, e.size)) return true; LOG("picture pack: damaged entry %d", slot); return false; }
#ifdef __vita__
static void fill(const Entry& e, uint8_t* d, uint8_t* pal, uint8_t* px) { // colours and rows to the graphics memory; there the rows are a multiple of eight long, and of two pixels in a byte the first is the lower half
  int n = e.fmt == F_P8 ? 256 : 16; memcpy(pal, d, (size_t)n * 4); d += n * 4; size_t row = e.fmt == F_P8 ? e.vw : (e.vw + 1u) / 2, to = e.fmt == F_P8 ? (e.vw + 7u) & ~7u : ((e.vw + 7u) & ~7u) / 2; if (n == 16) { uint8_t *p = d, *end = d + row * e.vh; for (; p + 16 <= end; p += 16) { uint8x16_t v = vld1q_u8(p); vst1q_u8(p, vorrq_u8(vshlq_n_u8(v, 4), vshrq_n_u8(v, 4))); } for (; p < end; p++) *p = (uint8_t)(*p << 4 | *p >> 4); }
  if (row == to) memcpy(px, d, row * e.vh); else for (int y = 0; y < e.vh; y++) memcpy(px + to * y, d + row * y, row); }
#endif
static void work(int slot, DataFile& f, std::vector<uint8_t>& t) { // the job must be in state 2
  const Entry& e = ent[slot]; Job& j = jobs[slot]; std::unique_ptr<uint8_t[]> d(new uint8_t[e.size]); if (!fetch(slot, d.get(), f, t)) memset(d.get(), 0, e.size);
#ifdef __vita__
  if (j.px) { fill(e, d.get(), j.pal, j.px); d.reset(); }
#endif
  Lock l(mx); j.d.swap(d); j.state = 3; }
static int take(bool any) { Lock l(mx); for (auto* q : {&urgent, &soon}) { while (!q->empty()) { int s = q->front(); q->pop_front(); if (jobs[s].state == 1) { jobs[s].state = 2; return s; } } if (!any) break; } return -1; }
bool objects_ahead(); static void loader() { std::vector<uint8_t> t; for (bool more = true;;) { if (more) { if (!sem.poll()) { more = objects_ahead() || small_ahead(); continue; } } else sem.wait(); int s = take(true); if (s >= 0) work(s, pfBg, t); } } // between the pictures it brings the rest of the data to memory
'''+s[b:]
one('bool port_open(const std::string& file, bool swapped) { std::vector<Entry> v; if (!table(portf, file, v)) return false;','bool port_open(const std::string& file, bool swapped) { std::vector<Entry> v; DataFile f; if (!table(f, file, v)) return false; portMem.resize((size_t)f.size); if (!f.read(0, portMem.data(), portMem.size())) { portMem.clear(); return false; }')
one('bool pack_open(const std::string& file) { bool ok = table(pf, file, ent); nGame = ent.size(); ent.insert(ent.end(), own.begin(), own.end()); jobs.resize(ent.size()); sys_thread(loader, T_LOADER); return ok; }',
'''bool pack_open(const std::string& file) {
  bool ok = table(pf, file, ent) && pfBg.open(file); nGame = ent.size(); if (ok) { std::vector<const Entry*> v; for (Entry& e : ent) v.push_back(&e); std::sort(v.begin(), v.end(), [](const Entry* a, const Entry* b) { return a->off < b->off; }); smallAt = smallEnd = v.empty() ? 0 : (int64_t)v[0]->off; for (const Entry* e : v) { if (e->csize > SMALL || (int64_t)e->off != smallEnd) break; smallEnd = (int64_t)(e->off + e->csize); } if (smallEnd - smallAt > 1 << 20) small = (uint8_t*)sys_block((size_t)(smallEnd - smallAt)); smallHave = smallAt; }
  ent.insert(ent.end(), own.begin(), own.end()); jobs = std::vector<Job>(ent.size()); held.resize(ent.size()); sys_thread(loader, T_LOADER); return ok; }''')
one('GLuint g = t->gl; glDeleteTextures(1, &g); t->gl = 0; t->bytes = 0; }','GLuint g = t->gl; glDeleteTextures(1, &g); t->gl = 0; t->bytes = 0; if (t->slot >= 0 && held[t->slot] == t) held[t->slot] = nullptr; }')
one('void tex_want(Texture* t) { if (!t || t->gl || t->rt || t->dyn) return; L(t); if (t->slot < 0) return; Lock l(mx); if (jobs[t->slot].state) return; jobs[t->slot].state = 1; queue.push_back(t->slot); sem.post(); }\n','')
one('std::vector<uint8_t> d; fetch(t->slot, d); drop_gl(t); t->pix.swap(d);','static std::vector<uint8_t> z; std::vector<uint8_t> d(e.size); fetch(t->slot, d.data(), pf, z); drop_gl(t); t->pix.swap(d);')
a=s.index('static void room(size_t need) {'); b=s.index('static uint32_t room_for(const Entry& e)')
s=s[:a]+s[b:]
# the drawing side
a=s.index('// the GL name of a picture, loading it if needed; 0 when there is nothing to show'); b=s.index('#ifndef __vita__\ndouble g_texUse[4];')
old=s[a:b]
i=old.index('  if (t->dyn) {'); k=old.index('return g; }',old.index('texTotal += t->bytes;'))+len('return g; }'); dyn=old[i:k]
s=s[:a]+r'''static bool paletted(const Entry& e) { return !g_texPlain && (e.fmt == F_P8 || e.fmt == F_P4); }
static void forget_early(int slot) { early.erase(std::remove(early.begin(), early.end(), slot), early.end()); } // slot is in the list once at most
static bool drop_early(int before) { // drops the oldest picture that was asked for before that time and never used
  int best = -1; for (int s : early) if (jobs[s].asked < before && (best < 0 || jobs[s].asked < jobs[best].asked)) { Lock l(mx); if (jobs[s].state == 3) best = s; } if (best < 0) return false; Job& j = jobs[best]; if (j.gl) { glDeleteTextures(1, &j.gl); texTotal -= room_for(ent[best]); j.gl = 0; j.pal = j.px = nullptr; } else { j.d.reset(); earlyBytes -= ent[best].size; } j.state = 0; forget_early(best); return true; }
static bool room(size_t need, int before) { // makes room by dropping what was not used since then
  while (texTotal + need > g_texBudget) { Texture* old = nullptr; for (Texture* t : live) if (!t->dyn && (int)t->used < before && (!old || t->used < old->used)) old = t; if (old) drop_gl(old); else if (!drop_early(before)) return false; } return true; }
static void ask(int slot, bool now) { // main thread only
  Job& j = jobs[slot]; { Lock l(mx); if (j.state) { if (now) { j.asked = g_frame; if (j.state == 1 && !j.urgent) { j.urgent = true; urgent.push_back(slot); } } return; } } // nobody else touches a job in state 0
  const Entry& e = ent[slot]; if (!now && (!paletted(e) && earlyBytes + e.size > 24 << 20 || !room(room_for(e), g_frame - 900))) return; // in advance only what doesn't push out anything from the last quarter of a minute
#ifdef __vita__
  if (paletted(e)) { room(room_for(e), g_frame - 1); glGenTextures(1, &j.gl); glBindTexture(GL_TEXTURE_2D, j.gl); params(e.filt, e.wrap, e.wrap); glCompressedTexImage2D(GL_TEXTURE_2D, 0, e.fmt == F_P8 ? GL_PALETTE8_RGBA8_OES : GL_PALETTE4_RGBA8_OES, e.vw, e.vh, 0, e.size, nullptr); j.pal = (uint8_t*)vglGetTexPaletteDataPointer(GL_TEXTURE_2D); j.px = (uint8_t*)vglGetTexDataPointer(GL_TEXTURE_2D); if (!j.pal || !j.px) { LOG("no graphics memory for a picture of %d x %d", e.vw, e.vh); glDeleteTextures(1, &j.gl); j.gl = 0; j.pal = j.px = nullptr; } else texTotal += room_for(e); }
#endif
  if (!j.gl) earlyBytes += e.size; early.push_back(slot); j.asked = g_frame; j.urgent = now; { Lock l(mx); j.state = 1; (now ? urgent : soon).push_back(slot); } sem.post(); }
static void wait_for(int slot) { // the background thread works on the same list; while it has this one, the main thread takes others that are needed now
  Job& j = jobs[slot]; { Lock l(mx); if (j.state == 3) return; } static std::vector<uint8_t> t; double a = real_now(); for (;;) { bool mine = false; { Lock l(mx); if (j.state == 3) break; if (j.state == 1) { j.state = 2; mine = true; } } int s = mine ? slot : take(false); if (s >= 0) work(s, pf, t); else nap(); } g_texWait += real_now() - a; g_texWaits++; }

// Which pictures usually follow which: recorded in test runs of the whole game (numbers only). When a picture turns up, the ones after it are brought to memory; a place or a story can have a list as well.
static std::vector<uint32_t> nextAt; static std::vector<uint16_t> nextTo; struct Place { uint32_t key, at, n; }; static std::vector<Place> places;
bool ahead_open(const std::string& file) {
  DataFile f; uint32_t h[6]; if (!f.open(file) || !f.read(0, h, 24) || h[0] != 0x4e58544e || h[1] != 1) return false; uint32_t c = 0; for (size_t i = 0; i < nGame; i++) c = c * 31 + (uint32_t)ent[i].pid + ent[i].file; if (h[2] != nGame || h[3] != c) { LOG("the list of the pictures' order belongs to other data"); return false; }
  nextAt.resize(nGame + 1); places.resize(h[4]); nextTo.resize(h[5]); int64_t at = 24; bool ok = f.read(at, nextAt.data(), nextAt.size() * 4); at += (int64_t)nextAt.size() * 4; ok = ok && f.read(at, places.data(), places.size() * 12); at += (int64_t)places.size() * 12; ok = ok && f.read(at, nextTo.data(), nextTo.size() * 2); if (!ok) { nextAt.clear(); places.clear(); nextTo.clear(); } return ok; }
static void bring(uint32_t at, uint32_t n) { for (uint32_t i = at; i < at + n && i < nextTo.size(); i++) { int s = nextTo[i]; if ((size_t)s >= nGame) continue; if (Texture* t = held[s]) t->used = std::max(t->used, (uint32_t)g_frame); else ask(s, false); } }
static void turned_up(int slot);
void tex_place(const std::string& name) { // called when a scene, a story or a page begins
#ifndef __vita__
  if (FILE* f = order_file()) fprintf(f, "place %08x %s\n", crc(name), name.c_str());
#endif
  uint32_t k = crc(name); for (Place& p : places) if (p.key == k) bring(p.at, p.n); }
static void turned_up(int slot) {
#ifndef __vita__
  if (FILE* f = order_file()) fprintf(f, "%d %d\n", slot, g_frame);
#endif
  if ((size_t)slot < nGame && !nextAt.empty()) bring(nextAt[slot], nextAt[slot + 1] - nextAt[slot]); }

void tex_need(Texture* t) { if (!t || t->gl || t->rt || t->dyn) return; L(t); if (t->slot >= 0) ask(t->slot, true); } // it will be drawn in this frame
// the GL name of a picture; 0 when there is nothing to show
uint32_t tex_gl(Texture* t) {
  if (!t) return 0; L(t); bool back = (int)t->used < g_frame - 90; t->used = (uint32_t)g_frame; if (t->rt) return t->gl; GLuint g = t->gl;
'''+dyn+r'''
  if (g) { if (back && t->slot >= 0) turned_up(t->slot); return g; } if (t->slot < 0) return 0; const int s = t->slot; const Entry& e = ent[s]; ask(s, true); wait_for(s); Job& j = jobs[s]; uint32_t sz = room_for(e);
  if (j.gl) { g = j.gl; j.gl = 0; j.pal = j.px = nullptr; } else { earlyBytes -= e.size; room(sz, g_frame - 1); glGenTextures(1, &g); glBindTexture(GL_TEXTURE_2D, g); params(e.filt, e.wrap, e.wrap); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); upload(e, j.d.get()); j.d.reset(); texTotal += sz; }
  j.state = 0; forget_early(s); held[s] = t; t->gl = g; t->bytes = sz; live.push_back(t); turned_up(s); return g; }
'''+s[b:]
one('void tex_frame() { tex_count(); if (texTotal > g_texBudget) room(0); }','void tex_frame() { tex_count(); if (texTotal > g_texBudget) room(0, g_frame - 1); if (g_frame % 64 == 0) drop_early(g_frame - 3600); }')
one('static uint32_t crc(const std::string& s) { uint32_t c = ~0u;','#ifndef __vita__\nstatic FILE* order_file() { static FILE* f; static bool looked; if (!looked) { looked = true; if (const char* n = getenv("ORDER")) f = fopen(n, "w"); } return f; } // tests: records which pictures turn up when\n#endif\nstatic uint32_t crc(const std::string& s) { uint32_t c = ~0u;')
s=s.replace('static void turned_up(int slot);\nvoid tex_place','void tex_place',1)
open(P+'tex.cpp','w').write(s)
