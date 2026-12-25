import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
# what the objects of the C# types themselves remember (the names of an enum) has to be kept as well
sub('runtime/gc.cpp','static std::vector<Obj*> work; static bool inMark;','static std::vector<Obj*> work, outside; static bool inMark;')
sub('runtime/gc.cpp','for (Obj** r : roots) gc_mark(*r); for (auto f : marks) f();','for (Obj** r : roots) gc_mark(*r); for (Obj* o : outside) scan(o); for (auto f : marks) f();')
sub('runtime/gc.cpp','void gc_root(Obj** p) { roots.push_back(p); }','void gc_root(Obj** p) { roots.push_back(p); } void gc_outside(Obj* o) { outside.push_back(o); }')
sub('runtime/rtapi.h','bool gc_marked(Obj* o); void gc_spread();','bool gc_marked(Obj* o); void gc_spread(); void gc_outside(Obj* o); // an object that doesn\'t lie in the managed memory, but refers to some that do')
sub('runtime/core.cpp','+ sizeof(O_System_RuntimeType)) = k; return k->typeObj = t; }','+ sizeof(O_System_RuntimeType)) = k; gc_outside(t); return k->typeObj = t; }')
# the strict mode of the memory-checked test program
sub('runtime/gc.cpp','static inline bool in_heap(const void* p)','''#ifdef GC_POISON // the memory-checked test program: what was collected is overwritten and locked at once, and GC_EVERY (pictures) and GC_ALLOC (new objects) make collections frequent, so a forgotten reference shows up every time and not once in a while
extern "C" void __asan_poison_memory_region(const volatile void*, size_t); extern "C" void __asan_unpoison_memory_region(const volatile void*, size_t); static int env_n(const char* n) { const char* e = getenv(n); return e ? atoi(e) : 0; }
static void open_up(void* p, size_t n) { __asan_unpoison_memory_region(p, n); } static void lock_up(void* p, size_t n) { open_up(p, n); if (n > 16) memset((char*)p + 16, 0xDD, n - 16); __asan_poison_memory_region(p, n); }
#else
static inline void open_up(void*, size_t) {} static inline void lock_up(void*, size_t) {}
#endif
static inline bool in_heap(const void* p)''')
sub('runtime/gc.cpp','if (!alive) { B.kind = 0; usedBlk--; if (b < hint) hint = b; return false; }','if (!alive) { B.kind = 0; usedBlk--; if (b < hint) hint = b; lock_up(p, BSZ); return false; }')
sub('runtime/gc.cpp','q[0] = nullptr; q[1] = freel[c]; freel[c] = q; } return true; }','q[0] = nullptr; q[1] = freel[c]; freel[c] = q; lock_up(q, sz); } return true; }')
sub('runtime/gc.cpp','void* p; if (size < 16) size = 16; const bool leaf = no_refs(k);','''void* p; if (size < 16) size = 16; const bool leaf = no_refs(k);
#ifdef GC_POISON
  static const int often = env_n("GC_ALLOC"); static int since_last; if (often && !inMark && ++since_last >= often) { since_last = 0; gc_collect(false); }
#endif''')
sub('runtime/gc.cpp','else p = small_slow(c); if (p) memset(p, 0, sz); }','else p = small_slow(c); if (p) { open_up(p, sz); memset(p, 0, sz); } }')
sub('runtime/gc.cpp','p = heap + ((size_t)b << BSH); memset(p, 0, size); } }','p = heap + ((size_t)b << BSH); open_up(p, n << BSH); memset(p, 0, size); } }')
sub('runtime/gc.cpp','usedBlk -= n; if (b < hint) hint = b; b += n - 1; }','usedBlk -= n; if (b < hint) hint = b; lock_up(heap + (b << BSH), (size_t)n << BSH); b += n - 1; }')
sub('runtime/gc.cpp','since = 0; tidyAt = 0; inMark = false; }','''since = 0; tidyAt = 0; inMark = false;
#ifdef GC_POISON
  sweep_all();
#endif
}''')
sub('runtime/gc.cpp','bool gc_wanted(bool black) { const size_t MB = 1 << 20;','''bool gc_wanted(bool black) { const size_t MB = 1 << 20;
#ifdef GC_POISON
  static const int every = env_n("GC_EVERY"); static int n; if (every && ++n >= every) { n = 0; return true; }
#endif
 ''')
print('ok')
