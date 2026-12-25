// LD_PRELOAD: who holds the memory that was taken between two moments (WHO_FROM, WHO_TO in seconds after the start)
#include <dlfcn.h>
#include <execinfo.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <malloc.h>
extern "C" void* __libc_malloc(size_t); extern "C" void __libc_free(void*); extern "C" void* __libc_realloc(void*, size_t); extern "C" void* __libc_calloc(size_t, size_t); extern "C" void* __libc_memalign(size_t, size_t);
enum { N = 1 << 21, D = 14 }; struct R { void* p; size_t n; void* s[D]; }; static R* tab; static pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER; static double t0, a = 6, b = 9; static bool dumped; static __thread bool in;
static double now() { timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static size_t h(void* p) { return ((size_t)p >> 4) * 0x9E3779B97F4A7C15ull >> 43; }
static void dump() { struct G { size_t n, c; R* r; }; static G g[4096]; int k = 0; for (int i = 0; i < N; i++) if (tab[i].p && tab[i].p != (void*)1) { int j = 0; while (j < k && memcmp(g[j].r->s, tab[i].s, sizeof tab[i].s)) j++; if (j == k) { if (k == 4096) continue; g[k++] = {0, 0, &tab[i]}; } g[j].n += tab[i].n; g[j].c++; }
  for (int q = 0; q < 6; q++) { int best = -1; for (int i = 0; i < k; i++) if (best < 0 || g[i].n > g[best].n) best = i; if (best < 0 || !g[best].n) break; fprintf(stderr, "[who] %.1f KB in %zu pieces\n", g[best].n / 1024., g[best].c); char** s = backtrace_symbols(g[best].r->s, D); for (int i = 2; i < D && g[best].r->s[i]; i++) fprintf(stderr, "    %s\n", s[i]); g[best].n = 0; } }
static void add(void* p, size_t n) { if (!p || in) return; if (!t0) { t0 = now(); if (getenv("WHO_FROM")) a = atof(getenv("WHO_FROM")); if (getenv("WHO_TO")) b = atof(getenv("WHO_TO")); } double t = now() - t0; if (t < a) return; in = true; pthread_mutex_lock(&m); if (!tab) tab = (R*)__libc_calloc(N, sizeof(R)); if (t > b) { if (!dumped) { dumped = true; dump(); } } else if (n > 64) { R* r = &tab[h(p)]; for (int i = 0; i < 64 && r->p && r->p != (void*)1; i++) r = r + 1 < tab + N ? r + 1 : tab; r->p = p; r->n = n; memset(r->s, 0, sizeof r->s); backtrace(r->s, D); } pthread_mutex_unlock(&m); in = false; }
static void del(void* p) { if (!p || in || !tab || dumped) return; in = true; pthread_mutex_lock(&m); R* r = &tab[h(p)]; for (int i = 0; i < 64 && r->p; i++) { if (r->p == p) { r->p = (void*)1; break; } r = r + 1 < tab + N ? r + 1 : tab; } pthread_mutex_unlock(&m); in = false; }
extern "C" void* malloc(size_t n) { void* p = __libc_malloc(n); add(p, n); return p; } extern "C" void free(void* p) { del(p); __libc_free(p); } extern "C" void* calloc(size_t a, size_t b) { void* p = __libc_calloc(a, b); add(p, a * b); return p; } extern "C" void* realloc(void* q, size_t n) { del(q); void* p = __libc_realloc(q, n); add(p, n); return p; } extern "C" void* memalign(size_t a, size_t n) { void* p = __libc_memalign(a, n); add(p, n); return p; } extern "C" int posix_memalign(void** o, size_t a, size_t n) { *o = __libc_memalign(a, n); add(*o, n); return *o ? 0 : 12; } extern "C" void* aligned_alloc(size_t a, size_t n) { return memalign(a, n); }
