import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
sub('runtime/gc.cpp','// the memory-checked test program: what was collected is overwritten and locked at once, and GC_EVERY','// the memory-checked test program: what was collected is overwritten, locked and not handed out again, and GC_EVERY')
sub('runtime/gc.cpp','__asan_poison_memory_region(p, n); }\n#else\nstatic inline void open_up(void*, size_t) {} static inline void lock_up(void*, size_t) {}\n#endif','__asan_poison_memory_region(p, n); }\nenum { AGAIN = false };\n#else\nenum { AGAIN = true }; static inline void open_up(void*, size_t) {} static inline void lock_up(void*, size_t) {}\n#endif')
sub('runtime/gc.cpp','if (!alive) { B.kind = 0; usedBlk--; if (b < hint) hint = b; lock_up(p, BSZ); return false; }','if (!alive) { B.kind = 0; usedBlk--; if (AGAIN && b < hint) hint = b; lock_up(p, BSZ); return false; }')
sub('runtime/gc.cpp','q[0] = nullptr; q[1] = freel[c]; freel[c] = q; lock_up(q, sz); } return true; }','q[0] = nullptr; if (AGAIN) { q[1] = freel[c]; freel[c] = q; } lock_up(q, sz); } return true; }')
sub('runtime/gc.cpp','usedBlk -= n; if (b < hint) hint = b; lock_up(','usedBlk -= n; if (AGAIN && b < hint) hint = b; lock_up(')
print('ok')
