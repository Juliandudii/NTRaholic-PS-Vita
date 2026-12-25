import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
sub('runtime/gc.cpp','enum { AGAIN = false };\n#else\nenum { AGAIN = true };','enum { AGAIN = false }; static void shut(void* p, size_t n) { __asan_poison_memory_region(p, n); madvise(p, n, MADV_DONTNEED); mprotect(p, n, PROT_NONE); } // whole blocks: nobody at all can read them\n#else\nenum { AGAIN = true }; static inline void shut(void*, size_t) {}')
sub('runtime/gc.cpp','if (AGAIN && b < hint) hint = b; lock_up(p, BSZ); return false; }','if (AGAIN && b < hint) hint = b; shut(p, BSZ); return false; }')
sub('runtime/gc.cpp','if (AGAIN && b < hint) hint = b; lock_up(heap + (b << BSH), (size_t)n << BSH);','if (AGAIN && b < hint) hint = b; shut(heap + (b << BSH), (size_t)n << BSH);')
sub('runtime/gc.cpp','stackTop = stack_top; cap = bytes & ~(size_t)(BSZ - 1);','stackTop = stack_top;\n#ifdef GC_POISON\n  bytes = (size_t)8 << 30;\n#endif\n  cap = bytes & ~(size_t)(BSZ - 1);')
sub('runtime/gc.cpp','if (++run == n) { hint = i + 1; usedBlk += n; return i + 1 - n; }','if (++run == n) { hint = i + 1; usedBlk += n;\n#ifdef GC_POISON\n  mprotect(heap + ((i + 1 - n) << BSH), n << BSH, PROT_READ | PROT_WRITE);\n#endif\n  return i + 1 - n; }')
print('ok')
