// Mark-and-sweep collector. Objects never move. The heap is one reserved range cut into 64 KB blocks;
// each block holds cells of one size, large objects take whole runs of blocks. The stack is scanned
// conservatively, heap objects precisely from the type tables.
#include "rtapi.h"
#include <stdlib.h>
#include <setjmp.h>
#ifdef __vita__
#include <psp2/kernel/sysmem.h>
#else
#include <sys/mman.h>
#endif
enum { BSH = 16, BSZ = 1 << BSH };
struct Blk { uint8_t kind, cls, sweep, leaf; uint32_t back, n; }; // kind: 0 free, 1 small, 2 large head, 3 large tail; leaf: only objects without references (texts, numbers, handles), so a collection never has to look into them
static uint8_t* heap; static size_t cap, nblk, hint, usedBlk; static Blk* blk; static uint32_t* mbits;
#define SIZES 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 384, 448, 512, 640, 768, 896, 1024, 1280, 1536, 1792, 2048, 2560, 3072, 4096, 5456, 6552, 8192, 10920, 13104, 16384, 21840, 32768
static const uint32_t SZ[] = {SIZES, SIZES}; /* the second half: blocks of leaves */
enum { NC = sizeof(SZ) / sizeof(SZ[0]), HALF = NC / 2 }; static uint8_t cls8[32768 / 8 + 1]; static void** freel[NC]; static uint8_t *bump[NC], *bumpEnd[NC]; static uint32_t sweepAt[NC];
static size_t since, live, tidyAt; static void* stackTop; static std::vector<Obj**> roots; static std::vector<void (*)()> marks, marked; static std::vector<Obj*> work, outside; static bool inMark;

void rt_heap_init(void* stack_top, size_t bytes) {
  stackTop = stack_top;
#ifdef GC_POISON
  bytes = (size_t)8 << 30;
#endif
  cap = bytes & ~(size_t)(BSZ - 1); nblk = cap >> BSH;
#ifdef __vita__
  SceUID id = sceKernelAllocMemBlock("managed heap", SCE_KERNEL_MEMBLOCK_TYPE_USER_RW, (cap + 0xFFFFF) & ~0xFFFFF, nullptr); void* p = nullptr; if (id < 0 || sceKernelGetMemBlockBase(id, &p) < 0) { LOG("no memory for the managed heap: %08x", id); abort(); } heap = (uint8_t*)p;
#else
  heap = (uint8_t*)mmap(nullptr, cap, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); if (heap == MAP_FAILED) abort();
#endif
  blk = (Blk*)calloc(nblk, sizeof(Blk)); mbits = (uint32_t*)calloc(cap / 16 / 32 + 1, 4); int c = 0; for (int i = 0; i <= 32768 / 8; i++) { while ((int)SZ[c] < i * 8) c++; cls8[i] = c; } }
#ifdef GC_POISON // the memory-checked test program: what was collected is overwritten, locked and not handed out again, and GC_EVERY (pictures) and GC_ALLOC (new objects) make collections frequent, so a forgotten reference shows up every time and not once in a while
extern "C" void __asan_poison_memory_region(const volatile void*, size_t); extern "C" void __asan_unpoison_memory_region(const volatile void*, size_t); static int env_n(const char* n) { const char* e = getenv(n); return e ? atoi(e) : 0; }
static void open_up(void* p, size_t n) { __asan_unpoison_memory_region(p, n); } static void lock_up(void* p, size_t n) { open_up(p, n); if (n > 16) memset((char*)p + 16, 0xDD, n - 16); __asan_poison_memory_region(p, n); }
enum { AGAIN = false }; static void shut(void* p, size_t n) { __asan_poison_memory_region(p, n); madvise(p, n, MADV_DONTNEED); mprotect(p, n, PROT_NONE); } // whole blocks: nobody at all can read them
#else
enum { AGAIN = true }; static inline void shut(void*, size_t) {} static inline void open_up(void*, size_t) {} static inline void lock_up(void*, size_t) {}
#endif
static inline bool in_heap(const void* p) { return (size_t)((const uint8_t*)p - heap) < cap; }
static inline bool tst(const void* p) { size_t g = ((const uint8_t*)p - heap) >> 4; return mbits[g >> 5] >> (g & 31) & 1; }

static int64_t take_blocks(size_t n) { for (int pass = 0; pass < 2; pass++) { size_t run = 0; for (size_t i = pass ? 0 : hint, e = pass ? nblk : nblk; i < e; i++) { if (blk[i].kind == 0) { if (++run == n) { hint = i + 1; usedBlk += n;
#ifdef GC_POISON
  mprotect(heap + ((i + 1 - n) << BSH), n << BSH, PROT_READ | PROT_WRITE);
#endif
  return i + 1 - n; } } else run = 0; } } return -1; }
// frees the dead cells of one block; returns false when the block became completely empty and was released
static bool sweep_block(size_t b) { Blk& B = blk[b]; B.sweep = 0; int c = B.cls; uint32_t sz = SZ[c], n = BSZ / sz; uint8_t* p = heap + (b << BSH); uint32_t alive = 0; for (uint32_t i = 0; i < n; i++) if (((Obj*)(p + i * sz))->klass && tst(p + i * sz)) alive++;
  if (!alive) { B.kind = 0; usedBlk--; if (AGAIN && b < hint) hint = b; shut(p, BSZ); return false; }
  if (alive < n) for (uint32_t i = 0; i < n; i++) { void** q = (void**)(p + (n - 1 - i) * sz); if (q[0] && tst(q)) continue; q[0] = nullptr; if (AGAIN) { q[1] = freel[c]; freel[c] = q; } lock_up(q, sz); } return true; }
static void sweep_all() { for (size_t b = 0; b < nblk; b++) if (blk[b].kind == 1 && blk[b].sweep) sweep_block(b); }
void gc_ahead() { for (int n = 512; n-- && tidyAt < nblk;) { size_t b = tidyAt++; if (blk[b].kind == 1 && blk[b].sweep) { sweep_block(b); return; } } } // one block in every picture, so that nobody who needs memory has to clean up many at once
static void* small_slow(int c) {
  for (int attempt = 0; attempt < 2; attempt++) {
    while (sweepAt[c] < nblk) { size_t b = sweepAt[c]++; if (blk[b].kind == 1 && blk[b].sweep && blk[b].cls == c) { sweep_block(b); if (freel[c]) { void** q = freel[c]; freel[c] = (void**)q[1]; return q; } } }
    int64_t b = take_blocks(1); if (b < 0) { sweep_all(); if (freel[c]) { void** q = freel[c]; freel[c] = (void**)q[1]; return q; } b = take_blocks(1); }
    if (b >= 0) { blk[b] = {1, (uint8_t)c, 0, c >= HALF, 0, 1}; uint8_t* p = heap + ((size_t)b << BSH); /* not cleared as a whole, that takes too long in the middle of a picture */ bump[c] = p + SZ[c]; bumpEnd[c] = p + BSZ / SZ[c] * SZ[c]; return p; }
    if (attempt == 0 && !inMark) gc_collect(false); }
  return nullptr; }
static inline bool no_refs(const TypeInfo* k) { if (!(k->flags & TF_ARR)) return !k->nrefs; const TypeInfo* e = k->elem; return (e->flags & TF_PTR) || ((e->flags & TF_VT) && !e->nrefs); }
Obj* gc_alloc(TypeInfo* k, size_t size) {
  void* p; if (size < 16) size = 16; const bool leaf = no_refs(k);
#ifdef GC_POISON
  static const int often = env_n("GC_ALLOC"); static int since_last; if (often && !inMark && ++since_last >= often) { since_last = 0; gc_collect(false); }
#endif
  if (size <= 32768) { int c = cls8[(size + 7) >> 3] + (leaf ? HALF : 0); uint32_t sz = SZ[c]; since += sz; if (void** q = freel[c]) { freel[c] = (void**)q[1]; p = q; } else if (bump[c] < bumpEnd[c]) { p = bump[c]; bump[c] += sz; } else p = small_slow(c); if (p) { open_up(p, sz); memset(p, 0, sz); } }
  else { size_t n = (size + BSZ - 1) >> BSH; since += n << BSH; int64_t b = take_blocks(n); if (b < 0) { sweep_all(); b = take_blocks(n); } if (b < 0) { gc_collect(false); sweep_all(); b = take_blocks(n); } if (b < 0) p = nullptr; else { blk[b] = {2, 0, 0, leaf, 0, (uint32_t)n}; for (size_t i = 1; i < n; i++) blk[b + i] = {3, 0, 0, leaf, (uint32_t)i, 0}; p = heap + ((size_t)b << BSH); open_up(p, n << BSH); memset(p, 0, size); } }
  if (UNLIKELY(!p)) { LOG("managed heap full: %zu bytes wanted for %s, %zu of %zu blocks used", size, type_full_name(k).c_str(), usedBlk, nblk); static bool once; if (once) abort(); once = true; throw_ex(find_type("System", "OutOfMemoryException"), "out of memory"); }
  ((Obj*)p)->klass = k; return (Obj*)p; }

static inline void mark(Obj* o) { const size_t at = (size_t)((const uint8_t*)o - heap); if (at >= cap) return; uint32_t &w = mbits[at >> 9], bit = 1u << (at >> 4 & 31); if (w & bit) return; w |= bit; if (!blk[at >> BSH].leaf) work.push_back(o); } void gc_mark(Obj* o) { mark(o); }
static inline void mark_word(uintptr_t w) { size_t off = w - (uintptr_t)heap; if (off >= cap) return; size_t b = off >> BSH; Blk* B = &blk[b]; uint8_t* p; if (B->kind == 1) { uint32_t sz = SZ[B->cls], i = (off & (BSZ - 1)) / sz; if (i >= BSZ / sz) return; p = heap + (b << BSH) + i * sz; } else if (B->kind == 2) p = heap + (b << BSH); else if (B->kind == 3) p = heap + ((b - B->back) << BSH); else return; if (((Obj*)p)->klass) gc_mark((Obj*)p); }
static inline void scan(Obj* o) {
  TypeInfo* k = o->klass; if (!(k->flags & TF_ARR)) { uint8_t* d = (uint8_t*)o + ((k->flags & TF_VT) ? k->boxoff : 0); for (int r = 0; r < k->nrefs; r++) mark(*(Obj**)(d + k->refs[r])); return; }
  TypeInfo* e = k->elem; Arr* a = (Arr*)o; if (e->flags & TF_PTR) return; if (!(e->flags & TF_VT)) { Obj** d = (Obj**)a->data; for (uint32_t i = 0; i < a->len; i++) { if (!(i & 7)) __builtin_prefetch(d + i + 24); mark(d[i]); } } else if (e->nrefs) { uint8_t* d = a->data; for (uint32_t i = 0; i < a->len; i++, d += k->size) for (int r = 0; r < e->nrefs; r++) mark(*(Obj**)(d + e->refs[r])); } }
// The console's memory answers slowly: an object that isn't in the cache costs 170 steps of waiting. So every object is asked for some places before its turn comes.
static void drain() { enum { AHEAD = 8 }; Obj* line[AHEAD] = {}; unsigned at = 0, n = 0; while (n || !work.empty()) { Obj* o = nullptr; if (!work.empty()) { o = work.back(); work.pop_back(); __builtin_prefetch(o); n++; } std::swap(o, line[at]); at = (at + 1) % AHEAD; if (o) { n--; scan(o); } } }
__attribute__((noinline, no_sanitize_address)) static void scan_stack() { jmp_buf jb; setjmp(jb); volatile uintptr_t here = 0; uintptr_t lo = (uintptr_t)&here & ~(sizeof(void*) - 1), hi = (uintptr_t)stackTop; for (uintptr_t* j = (uintptr_t*)&jb; j < (uintptr_t*)(&jb + 1); j++) mark_word(*j); for (uintptr_t a = lo; a < hi; a += sizeof(void*)) mark_word(*(uintptr_t*)a); }
int g_gcRuns; void gc_collect(bool) { g_gcRuns++; for (int c = 0; c < NC; c++) for (uint8_t* q = bump[c]; q < bumpEnd[c]; q += SZ[c]) *(void**)q = nullptr; // what was never handed out holds no object
  sweep_all(); inMark = true; for (size_t b = 0, e; b < nblk; b = e + 1) { for (e = b; e < nblk && blk[e].kind; e++) {} if (e > b) memset(mbits + b * (BSZ / 16 / 32), 0, (e - b) * (BSZ / 16 / 8)); } work.reserve(1 << 14);
  for (int i = 0; i < n_all_statics; i++) for (uintptr_t *w = (uintptr_t*)all_statics[i].p, *e = w + all_statics[i].size / sizeof(uintptr_t); w < e; w++) mark_word(*w);
  for (Obj** r : roots) gc_mark(*r); for (Obj* o : outside) scan(o); for (auto f : marks) f(); scan_stack(); drain(); for (auto f : marked) { f(); drain(); }
  live = 0; for (size_t b = 0; b < nblk; b++) { Blk& B = blk[b]; if (B.kind == 1) B.sweep = 1; else if (B.kind == 2) { if (!tst(heap + (b << BSH))) { uint32_t n = B.n; for (uint32_t i = 0; i < n; i++) blk[b + i].kind = 0; usedBlk -= n; if (AGAIN && b < hint) hint = b; shut(heap + (b << BSH), (size_t)n << BSH); b += n - 1; } else live += (size_t)B.n << BSH; } else if (B.kind == 0) continue; }
  
#ifdef GC_STAT // what the heap consists of
  std::unordered_map<TypeInfo*, std::pair<size_t, size_t>> h; size_t nl = 0, bl = 0, no = 0, bo = 0; for (size_t b = 0; b < nblk; b++) if (blk[b].kind == 1) { uint32_t sz = SZ[blk[b].cls]; for (uint32_t i = 0; i < BSZ / sz; i++) { Obj* o = (Obj*)(heap + (b << BSH) + i * sz); if (!o->klass || !tst(o)) continue; if (blk[b].leaf) { nl++; bl += sz; } else { no++; bo += sz; auto& e = h[o->klass]; e.first++; e.second += sz; } } } else if (blk[b].kind == 2) { size_t z = (size_t)blk[b].n << BSH; if (blk[b].leaf) { nl++; bl += z; } else { no++; bo += z; auto& e = h[((Obj*)(heap + (b << BSH)))->klass]; e.first++; e.second += z; } }
  LOG("[heap] %zu objects without references, %zu KB; %zu others, %zu KB", nl, bl >> 10, no, bo >> 10); std::vector<std::pair<TypeInfo*, std::pair<size_t, size_t>>> v(h.begin(), h.end()); std::sort(v.begin(), v.end(), [](auto& a, auto& b) { return a.second.first > b.second.first; }); for (size_t i = 0; i < v.size() && i < 40; i++) LOG("[heap]  %7zu  %6zu KB  %s", v[i].second.first, v[i].second.second >> 10, type_full_name(v[i].first).c_str());
#endif
  for (int c = 0; c < NC; c++) { freel[c] = nullptr; bump[c] = bumpEnd[c] = nullptr; sweepAt[c] = 0; } since = 0; tidyAt = 0; inMark = false;
#ifdef GC_POISON
  sweep_all();
#endif
}
// A collection takes several pictures' time. While nobody can see that (black) it is worth it early; elsewhere it waits until the room runs out.
bool gc_wanted(bool black) { const size_t MB = 1 << 20;
#ifdef GC_POISON
  static const int every = env_n("GC_EVERY"); static int n; if (every && ++n >= every) { n = 0; return true; }
#endif
  return since > (black ? 3 : 32) * MB || (since > 4 * MB && (usedBlk << BSH) + 10 * MB > cap); }
size_t gc_live_bytes() { return usedBlk << BSH; } size_t gc_since_bytes() { return since; } size_t gc_used_blocks() { return usedBlk; }
void gc_root(Obj** p) { roots.push_back(p); } void gc_outside(Obj* o) { outside.push_back(o); } void gc_on_mark(void (*fn)()) { marks.push_back(fn); }
void gc_on_marked(void (*fn)()) { marked.push_back(fn); } bool gc_marked(Obj* o) { return tst(o); } void gc_spread() { drain(); }
