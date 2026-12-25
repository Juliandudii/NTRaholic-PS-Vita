// Saves and settings are written by a thread of their own, one file after the other: the memory card can take longer than a picture stays on the screen. Until a file is written, its content is known here.
// A file is either completely the new one or completely the old one, whenever the power goes off: the new content goes into <name>.tmp and is read back from the card, only then the names change,
// first the old file's (to <name>.old or what disk_keep says), then the new one's. Every file ends with the name its forerunner gets, its length and a checksum. What an interrupted change of names left behind is put in order before a file is used for the first time.
#include "disk.h"
#include "sys.h"
#include "../runtime/rtapi.h"
#include <cstdio>
#include <deque>
#include <map>
#include <set>
#include <unistd.h>
#ifdef __vita__
#include <psp2/io/devctl.h>
#include <psp2/io/fcntl.h>
#endif
struct Act { char kind; std::string a, b; std::shared_ptr<std::string> d; std::shared_ptr<DiskPart> part; size_t at = 0, n = 0; }; static std::deque<Act> acts; static bool busy; static std::vector<std::string> lost, repaired; static Mutex mx; static Sem sem; // kind: write, move, remove, get
enum { CARD, HERE, NONE, LATER }; struct View { int k = CARD; std::shared_ptr<std::string> d; }; static std::map<std::string, View> views; // what a file will be once everything is done: as it is on the card, this text, no file, or known only then
static View view(const std::string& p) { auto i = views.find(p); return i == views.end() ? View() : i->second; } static std::map<std::string, std::string> keeps;

// ---- the card
#ifndef __vita__ // tests: DISK_STOP=<n>: the power goes off at the n-th step, in the middle of what is being written; DISK_STEPS=<file>: how many steps there were
static void step(FILE* f = nullptr, const std::string* d = nullptr) { static int n, stop = getenv("DISK_STOP") ? atoi(getenv("DISK_STOP")) : 0; n++; if (n == stop) { if (f && d) { fwrite(d->data(), 1, d->size() / 2, f); fflush(f); } fprintf(stderr, "[test] the power goes off at step %d\n", n); _exit(9); } static const char* o = getenv("DISK_STEPS"); if (o) if (FILE* t = fopen(o, "w")) { fprintf(t, "%d\n", n); fclose(t); } }
#else
static void step(FILE* = nullptr, const std::string* = nullptr) {}
#endif
namespace { struct Tail { char magic[8]; uint32_t size, sum, keep; }; } // size: of everything before it, sum: over that, keep: how long the forerunner's name is, which stands right before
 static const char MAGIC[9] = "NTXwhole"; static_assert(sizeof(Tail) == 20, "the end of a file");
static uint32_t sum(const void* d, size_t n) { static uint32_t t[256]; if (!t[1]) for (uint32_t i = 0; i < 256; i++) { uint32_t c = i; for (int k = 0; k < 8; k++) c = c & 1 ? c >> 1 ^ 0xedb88320u : c >> 1; t[i] = c; } uint32_t c = ~0u; for (const uint8_t *p = (const uint8_t*)d, *e = p + n; p < e; p++) c = t[(c ^ *p) & 255] ^ c >> 8; return ~c; } static uint32_t check(const std::string& d, uint32_t keep) { return sum(d.data(), d.size()) + keep * 0x9E3779B1u; }
static bool there(const std::string& p) { FILE* f = fopen(p.c_str(), "rb"); if (f) fclose(f); return f; } static void drop(const std::string& p) { step(); remove(p.c_str()); }
static bool rename_to(const std::string& a, const std::string& b) { if (there(b)) drop(b); step(); return rename(a.c_str(), b.c_str()) == 0; }
enum { NOTHING, WHOLE, PLAIN, BROKEN }; static int whole(const std::string& p, std::string& o, std::string* keep = nullptr) { // the content of a file without its end, and whether it is what was written: a plain file comes from elsewhere or from the port's first version
  o.clear(); FILE* f = fopen(p.c_str(), "rb"); if (!f) return NOTHING; char t[4096]; size_t n; while ((n = fread(t, 1, sizeof t, f)) > 0) o.append(t, n); bool bad = ferror(f); fclose(f); if (bad) return BROKEN; Tail e; if (o.size() < sizeof e) return PLAIN; memcpy(&e, o.data() + o.size() - sizeof e, sizeof e); if (memcmp(e.magic, MAGIC, 8)) return PLAIN; o.resize(o.size() - sizeof e); if (o.size() != e.size || check(o, e.keep) != e.sum || e.keep > e.size) return BROKEN; if (keep) *keep = o.substr(o.size() - e.keep); o.resize(o.size() - e.keep); return WHOLE; }
static Mutex om; static std::set<std::string> seen, broken; static void order(const std::string& p) { // the power went off while this file was written: complete, or as if nothing had been
  Lock l(om); if (!seen.insert(p).second) return; const std::string t = p + ".tmp", x = p + ".x", b = p + ".before"; if (there(x)) { if (!there(p)) rename_to(x, p); else if (!there(b)) rename_to(x, b); else drop(x); } // two files were changing places
  if (!there(t)) return; std::string o, keep; int k = whole(t, o, &keep); if (k == WHOLE || (k == PLAIN && !there(p))) { if (there(p)) { if (keep.empty()) drop(p); else rename_to(p, p.substr(0, p.rfind('/') + 1) + keep); } rename_to(t, p); LOG("%s: finished what was interrupted", p.c_str()); } else drop(t); }
static bool card_read(const std::string& p, std::string& o, size_t at, size_t most) {
  order(p); if (!at && most == (size_t)-1) { int k = whole(p, o); if (k == WHOLE || k == PLAIN) return true; if (k == NOTHING) return false; LOG("%s is damaged", p.c_str()); { Lock l(om); broken.insert(p); } if (whole(p + ".old", o) == WHOLE || whole(p + ".before", o) == WHOLE) { Lock l(mx); repaired.push_back(p); return true; } return false; }
  FILE* f = fopen(p.c_str(), "rb"); if (!f) return false; o.clear(); bool ok = !at || !fseek(f, (long)at, SEEK_SET); char t[4096]; size_t n; while (ok && o.size() < most && (n = fread(t, 1, std::min(sizeof t, most - o.size()), f)) > 0) o.append(t, n); fclose(f); return ok; }
#ifdef __vita__
static void card_rest() { sceIoSync("ux0:", 0); } // the names, too
#else
static void card_rest() {}
#endif
static bool card_write(const std::string& p, const std::string& d, const std::string& keep) {
  order(p); const std::string t = p + ".tmp"; const std::string name = keep.substr(keep.rfind('/') + 1), all = d + name; Tail e{}; memcpy(e.magic, MAGIC, 8); e.size = (uint32_t)all.size(); e.keep = (uint32_t)name.size(); e.sum = check(all, e.keep); step(); FILE* f = fopen(t.c_str(), "wb"); if (!f) { LOG("cannot write %s", t.c_str()); return false; }
  step(f, &all); bool ok = fwrite(all.data(), 1, all.size(), f) == all.size() && fwrite(&e, 1, sizeof e, f) == sizeof e && fflush(f) == 0; static bool told; if (fsync(fileno(f)) && !told) { told = true; LOG("the card can't be asked to finish writing"); } ok = fclose(f) == 0 && ok; std::string back; if (!ok || whole(t, back) != WHOLE || back != d) { LOG("%s is not complete", t.c_str()); remove(t.c_str()); return false; }
  bool bad; { Lock l(om); bad = broken.erase(p) > 0; } if (there(p) && (bad || keep.empty() || !rename_to(p, keep))) drop(p); if (rename_to(t, p)) { card_rest(); return true; } if (!keep.empty() && !there(p) && there(keep)) rename_to(keep, p); return false; }

// ---- what is still to be done
static bool part_of(const std::string& d, size_t at, size_t most, std::string& o) { o = at < d.size() ? d.substr(at, most) : std::string(); return true; }
static void writer() {
  for (;;) { sem.wait(); Act a; { Lock l(mx); if (acts.empty()) continue; a = std::move(acts.front()); acts.pop_front(); busy = true; } bool ok = true;
    if (a.kind == 'w') ok = card_write(a.a, *a.d, a.b); else if (a.kind == 'm') { order(a.a); if (there(a.a)) rename_to(a.a, a.b); } else if (a.kind == 'r') { drop(a.a); remove((a.a + ".tmp").c_str()); } else { std::string o; bool got = card_read(a.a, o, a.at, a.n) && o.size() == a.n; Lock l(mx); a.part->data.swap(o); a.part->state = got ? 1 : 2; }
    Lock l(mx); if (!ok) { lost.push_back(a.a); for (const std::string& p : {a.a, a.b}) { auto i = views.find(p); if (i != views.end() && (p == a.b || i->second.d == a.d)) views.erase(i); /* nothing has changed */ } } busy = false; if (acts.empty()) views.clear(); } }
static void add(Act&& a) { static bool on; if (!on) { on = true; sys_thread(writer, T_DISK); } acts.push_back(std::move(a)); sem.post(); } // with the lock held
void disk_keep(const std::string& p, const std::string& n) { keeps[p] = n; }
void disk_write(const std::string& p, std::string d) { std::string k = p + ".old"; auto i = keeps.find(p); if (i != keeps.end()) { k = i->second; keeps.erase(i); } Lock l(mx); auto s = std::make_shared<std::string>(std::move(d)); View v = view(p); if (v.k != NONE && !k.empty()) views[k] = v.k == CARD ? View{LATER} : v; views[p] = {HERE, s}; add({'w', p, k, s}); }
void disk_move(const std::string& a, const std::string& b) { Lock l(mx); View v = view(a); views[b] = v.k == CARD ? View{LATER} : v; views[a] = {NONE}; add({'m', a, b}); }
void disk_remove(const std::string& p) { Lock l(mx); views[p] = {NONE}; add({'r', p}); }
void disk_rest() { for (;;) { { Lock l(mx); if (acts.empty() && !busy) return; } nap(); } } bool disk_failed() { Lock l(mx); return !lost.empty(); } bool disk_failed(std::vector<std::string>& p) { Lock l(mx); if (lost.empty() || busy || !acts.empty()) return false; p.swap(lost); lost.clear(); return true; }
bool disk_repaired(std::string& p) { Lock l(mx); if (repaired.empty()) return false; p = repaired.back(); repaired.pop_back(); return true; }
static bool known(const std::string& p, View& v) { for (;;) { { Lock l(mx); v = view(p); } if (v.k != LATER) return v.k != CARD; disk_rest(); } }
bool disk_read(const std::string& p, std::string& o, size_t at, size_t most) { View v; if (known(p, v)) return v.k == HERE && part_of(*v.d, at, most, o); return card_read(p, o, at, most); }
bool disk_older(const std::string& p, std::string& o) { disk_rest(); if (!there(p)) return false; /* deleted, not damaged */ for (const char* e : {".old", ".before"}) { int k = whole(p + e, o); if (k == WHOLE || k == PLAIN) { Lock l(mx); repaired.push_back(p); return true; } } return false; }
bool disk_there(const std::string& p) { View v; if (known(p, v)) return v.k == HERE; order(p); return there(p); }
std::shared_ptr<DiskPart> disk_ask(const std::string& p, size_t at, size_t n) { auto r = std::make_shared<DiskPart>(); Lock l(mx); View v = view(p); if (v.k == HERE) { part_of(*v.d, at, n, r->data); r->state = r->data.size() == n ? 1 : 2; } else if (v.k == NONE) r->state = 2; else { Act a{'g', p}; a.part = r; a.at = at; a.n = n; add(std::move(a)); } return r; }
int disk_state(const DiskPart& p) { Lock l(mx); return p.state; }
bool file_write(const std::string& p, std::string d) { disk_write(p, std::move(d)); return true; } bool file_read(const std::string& p, std::string& o) { return disk_read(p, o); } bool file_older(const std::string& p, std::string& o) { return disk_older(p, o); }
