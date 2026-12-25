// Saves on the memory card (engine/disk.cpp): the power goes off at every single step of every kind of change, and afterwards each file has to be completely the old one or completely the new one.
// disk_test <empty folder>
#include "../engine/disk.h"
#include "../engine/sys.h"
#include "../runtime/rtapi.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <map>
#include <sys/stat.h>
#include <sys/wait.h>
#include <dirent.h>
void rt_log(const char*, ...) {} void sys_thread(void (*fn)(), int) { std::thread(fn).detach(); }
static std::string dir; static std::string at(const std::string& n) { return dir + "/" + n; }
static std::string made(const std::string& what, size_t n) { std::string s = what + "|"; uint32_t r = 7; for (char c : what) r = r * 31 + (uint8_t)c; while (s.size() < n) { r = r * 1664525 + 1013904223; s += (char)(r >> 24); } return s; } // a content that can be told from every other and from a part of itself
static const char* const WHAT[] = {"older", "old", "new", "day", "last"}; static size_t size_of(const std::string& f) { return f.find("picture") != std::string::npos ? 263216 : f.find("prefs") != std::string::npos ? 700 : 1704; }
static void raw(const std::string& f, const std::string& d) { FILE* o = fopen(at(f).c_str(), "wb"); fwrite(d.data(), 1, d.size(), o); fclose(o); }
static std::string state(const std::string& f) { std::string d; if (!disk_read(at(f), d)) return disk_there(at(f)) ? "BAD" : "-"; for (const char* w : WHAT) if (d == made(w, size_of(f))) return w; return "BAD"; }
static int child(const std::function<int()>& f) { fflush(stdout); pid_t p = fork(); if (!p) _exit(f()); int st; waitpid(p, &st, 0); return WIFEXITED(st) ? WEXITSTATUS(st) : 99; }
static void clean() { if (DIR* d = opendir(dir.c_str())) { while (dirent* e = readdir(d)) if (e->d_name[0] != '.') remove(at(e->d_name).c_str()); closedir(d); } }
static const char *G = "ntr2.dontdeletethisdata", *P = "slot2.picture", *A = "ntr0.dontdeletethisdata", *Y = "ntr8.dontdeletethisdata", *C = "prefs.txt";
static void put(const std::string& f, const char* w) { disk_write(at(f), made(w, size_of(f))); }
static void before(bool plain) { clean(); child([plain] { for (const char* f : {G, P}) { std::string b = std::string(f) + ".before"; if (plain) { raw(b, made("older", size_of(f))); raw(f, made("old", size_of(f))); } else { put(f, "older"); disk_keep(at(f), at(b)); put(f, "old"); } } if (plain) { raw(A, made("old", size_of(A))); raw(Y, made("day", size_of(Y))); raw(C, made("old", size_of(C))); } else { put(A, "old"); put(Y, "day"); put(C, "old"); } disk_rest(); return disk_failed() ? 1 : 0; }); }
struct Case { const char* name; std::function<void()> act; std::function<bool(std::map<std::string, std::string>&, bool)> good; };
int main(int n, char** v) {
  if (n < 2) return 1; dir = v[1]; mkdir(dir.c_str(), 0755); const std::string gb = std::string(G) + ".before", pb = std::string(P) + ".before", ao = std::string(A) + ".old", co = std::string(C) + ".old"; typedef std::map<std::string, std::string> M;
  const Case cases[] = {
    {"save over a slot", [&] { disk_keep(at(G), at(gb)); put(G, "new"); disk_keep(at(P), at(pb)); put(P, "new"); }, [&](M& s, bool end) { bool a = s[G] == "new" ? s[gb] == "old" : s[G] == "old" && (s[gb] == "older" || s[gb] == "-"), b = s[P] == "new" ? s[pb] == "old" : s[P] == "old" && (s[pb] == "older" || s[pb] == "-"); return a && b && (!end || (s[G] == "new" && s[P] == "new")); }},
    {"automatic save, next day", [&] { disk_keep(at(A), at(Y)); put(A, "new"); }, [&](M& s, bool end) { return s[A] == "new" ? s[Y] == "old" : !end && s[A] == "old" && (s[Y] == "day" || s[Y] == "-"); }},
    {"automatic save, same day", [&] { put(A, "new"); put(A, "last"); }, [&](M& s, bool end) { return (s[A] == "last" || (!end && (s[A] == "old" || s[A] == "new"))) && s[Y] == "day" && s[ao] != "BAD"; }},
    {"settings", [&] { put(C, "new"); }, [&](M& s, bool end) { return s[C] == "new" || (!end && s[C] == "old"); }},
    {"bring back", [&] { for (const char* f : {G, P}) { std::string a = at(f); disk_move(a, a + ".x"); disk_move(a + ".before", a); disk_move(a + ".x", a + ".before"); } }, [&](M& s, bool end) { auto ok = [&](const char* f, const std::string& b) { return (s[f] == "older" && s[b] == "old") || (!end && s[f] == "old" && s[b] == "older"); }; return ok(G, gb) && ok(P, pb); }},
    {"delete", [&] { disk_move(at(G), at(gb)); disk_move(at(P), at(pb)); }, [&](M& s, bool end) { auto ok = [&](const char* f, const std::string& b) { return (s[f] == "-" && s[b] == "old") || (!end && s[f] == "old" && (s[b] == "older" || s[b] == "-")); }; return ok(G, gb) && ok(P, pb); }}};
  int runs = 0, bad = 0; for (int plain = 0; plain < 2; plain++) for (const Case& c : cases) for (int k = 1; k < 200; k++) {
    before(plain); int end = child([&] { setenv("DISK_STOP", std::to_string(k).c_str(), 1); c.act(); disk_rest(); return disk_failed() ? 1 : 0; }); runs++; int pipefd[2]; if (pipe(pipefd)) return 1;
    child([&] { std::string o; for (const std::string& f : {std::string(G), gb, std::string(P), pb, std::string(A), ao, std::string(Y), std::string(C), co}) o += f + "=" + state(f) + "\n"; for (int again = 0; again < 1; again++) { if (disk_there(at(std::string(G) + ".tmp")) || disk_there(at(std::string(P) + ".tmp")) || disk_there(at(std::string(G) + ".x"))) o += "left=BAD\n"; } write(pipefd[1], o.data(), o.size()); return 0; }); close(pipefd[1]);
    std::string o; char t[4096]; ssize_t r; while ((r = read(pipefd[0], t, sizeof t)) > 0) o.append(t, (size_t)r); close(pipefd[0]); M s; for (size_t i = 0; i < o.size();) { size_t e = o.find('\n', i), q = o.find('=', i); s[o.substr(i, q - i)] = o.substr(q + 1, e - q - 1); i = e + 1; }
    if ((end != 0 && end != 9) || s.count("left") || !c.good(s, end == 0)) { bad++; printf("%s (%s files), step %d, end %d:\n%s", c.name, plain ? "plain" : "own", k, end, o.c_str()); } if (end == 0) { printf("%-26s %s files: %d places to stop\n", c.name, plain ? "plain" : "own", k - 1); break; } }
  // damaged files: the one before is used, and nothing wrong is ever returned
  int hurt = 0, saved = 0, wrong = 0; for (int k = 0; k < 400; k++) { bool sign = false; // the mark itself is what got damaged
    before(false); std::string d; { FILE* f = fopen(at(G).c_str(), "rb"); char t[4096]; size_t r = fread(t, 1, sizeof t, f); fclose(f); d.assign(t, r); } srand(k); if (k % 4 == 0) d.resize((size_t)rand() % (d.size() - 20) + 20); else if (k % 4 == 1) memset(&d[0], 0, d.size()); else { size_t i = (size_t)rand() % d.size(); d[i] ^= (char)(1 << rand() % 8); sign = i >= d.size() - 20 && i < d.size() - 12; } raw(G, d);
    int r = child([&] { std::string o; bool ok = disk_read(at(G), o); std::string f; bool told = disk_repaired(f); if (!ok) return 3; if (o == made("older", size_of(G))) return told && f == at(G) ? 0 : 4; return o == made("old", size_of(G)) ? 5 : 2; }); hurt++; if (r == 0) saved++; else if (r != 2 || (k % 4 > 1 && !sign)) { wrong++; printf("damage %d: %d\n", k, r); } } // 2: without its end it looks like a plain file; whoever reads it has to notice and asks for the older one
  clean(); printf("%d interrupted changes, %d wrong; %d damaged files, %d replaced by the one before, %d without a recognisable end, %d wrong\n", runs, bad, hurt, saved, hurt - saved - wrong, wrong); return bad || wrong; }
