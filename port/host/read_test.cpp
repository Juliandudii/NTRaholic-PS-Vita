// Reads every object of every data file and reports anything that does not fit its description.
#include "gfx.h"
#include <map>
std::string persistent_dir() { return "/tmp"; } 
int main(int argc, char** argv) {
  int top; rt_init(&top, 900u << 20); objects_init(); data_open(argv[1]);
  for (int i = 2; i < argc; i++) { SFile* f = sfile(argv[i]); if (!f) continue; std::map<int, int> n; int skipped = 0; std::map<std::string, int> miss;
    for (size_t k = 0; k < f->recs.size(); k++) { UObj* o = nullptr; try { o = f->at((int)k); if (!o) { skipped++; if (f->cls_of((int)k) == 114) miss["script"]++; continue; } if (o->cls != 74 && o->cls != 91) load_now(o); } catch (ManagedEx& e) { LOG("exception %s in %lld class %d", ex_text(e.obj).c_str(), (long long)f->recs[k].pid, f->cls_of((int)k)); } if (o) n[o->cls]++; }
    printf("%s: %zu objects, skipped %d (scripts %d);", argv[i], f->recs.size(), skipped, miss["script"]); for (auto& e : n) printf(" %d:%d", e.first, e.second); printf("\n"); }
  printf("live managed bytes %zu\n", gc_live_bytes()); }
