// Unpacks one LZ4 block: pictures and the game's objects are stored like that. Copies 16 bytes at a time wherever there is room behind the target.
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#ifdef __ARM_NEON
#include <arm_neon.h>
static inline void lz16(uint8_t* d, const uint8_t* s) { vst1q_u8(d, vld1q_u8(s)); } static inline void lz8(uint8_t* d, const uint8_t* s) { vst1_u8(d, vld1_u8(s)); }
#else
static inline void lz16(uint8_t* d, const uint8_t* s) { memcpy(d, s, 16); } static inline void lz8(uint8_t* d, const uint8_t* s) { memcpy(d, s, 8); }
#endif
static bool unlz4(const uint8_t* s, size_t n, uint8_t* d, size_t cap) {
  const uint8_t* const se = s + n; uint8_t *o = d, *const oe = d + cap;
  while (s < se) {
    const unsigned t = *s++; size_t l = t >> 4; // bytes as they are
    if (l == 15) { uint8_t b; do { if (s >= se) return false; b = *s++; l += b; } while (b == 255); } if ((size_t)(se - s) < l || (size_t)(oe - o) < l) return false;
    if ((size_t)(se - s) >= l + 16 && (size_t)(oe - o) >= l + 16) { for (size_t i = 0; i < l; i += 16) lz16(o + i, s + i); } else memcpy(o, s, l); o += l; s += l; if (s >= se) break;
    if (se - s < 2) return false; const size_t off = s[0] | s[1] << 8; s += 2; if (!off || off > (size_t)(o - d)) return false; // a piece that was there before
    size_t m = t & 15; if (m == 15) { uint8_t b; do { if (s >= se) return false; b = *s++; m += b; } while (b == 255); } m += 4; if ((size_t)(oe - o) < m) return false; const uint8_t* q = o - off; uint8_t* const e = o + m;
    if (off == 1) memset(o, *q, m); else if ((size_t)(oe - o) >= m + 16) { if (off >= 16) for (; o < e; o += 16, q += 16) lz16(o, q); else if (off >= 8) for (; o < e; o += 8, q += 8) lz8(o, q); else for (; o < e; o++, q++) *o = *q; } else for (; o < e; o++, q++) *o = *q; o = e; }
  return o == oe; }
// The same in pieces: a large picture never lies in memory as a whole, only the last 64 KB (as far as a repetition can reach back) and the piece that is being made.
// So everything stays in the processor's cache, and what is done with each piece finds it there.
struct Unlz4 { const uint8_t *s, *se; size_t lit = 0, len = 0, off = 0; int at = 0; bool bad = false; // at: what comes next: 0 a new sequence, 1 bytes as they are, 2 the distance, 3 a repetition, 4 nothing
  Unlz4(const uint8_t* p, size_t n) : s(p), se(p + n) {}
  size_t more(uint8_t* const d, const size_t n, const size_t before) { // writes the next n bytes to d and says how many there were. In front of d lie the "before" bytes that were made last; behind it 16 bytes must be free
    uint8_t *o = d, *const oe = d + n;
    while (o < oe && at < 4) {
      if (at == 0) { if (s >= se) { at = 4; break; } __builtin_prefetch(s + 192); const unsigned t = *s++; lit = t >> 4; len = t & 15; if (lit == 15) { uint8_t b; do { if (s >= se) return fail(); b = *s++; lit += b; } while (b == 255); } if ((size_t)(se - s) < lit) return fail(); at = 1; }
      if (at == 1) { const size_t l = lit < (size_t)(oe - o) ? lit : (size_t)(oe - o); if ((size_t)(se - s) >= l + 16) for (size_t i = 0; i < l; i += 16) { lz16(o + i, s + i); if (!(i & 31)) __builtin_prefetch(s + i + 192); } else memcpy(o, s, l); o += l; s += l; lit -= l; if (lit) break; at = s >= se ? 4 : 2; if (at == 4) break; }
      if (at == 2) { if (se - s < 2) return fail(); off = s[0] | s[1] << 8; s += 2; if (!off || off > before + (size_t)(o - d)) return fail(); if (len == 15) { uint8_t b; do { if (s >= se) return fail(); b = *s++; len += b; } while (b == 255); } len += 4; at = 3; if (o == oe) break; }
      const size_t m = len < (size_t)(oe - o) ? len : (size_t)(oe - o); const uint8_t* q = o - off; uint8_t* const e = o + m;
      if (off >= 16) for (; o < e; o += 16, q += 16) lz16(o, q); else if (off == 1) memset(o, *q, m); else if (off >= 8) for (; o < e; o += 8, q += 8) lz8(o, q); else { // short pattern: once it has been laid out over 8 bytes or more, it goes on in steps of 8
        for (int i = 0; i < 8; i++) o[i] = q[i]; const size_t far = off * (size_t)((7 + off) / off); for (o += 8; o < e; o += 8) lz8(o, o - far); }
      o = e; len -= m; if (!len) at = 0; }
    return (size_t)(o - d); }
  bool over() const { return !bad && s >= se && !lit && (at == 4 || at == 0); }
private: size_t fail() { bad = true; at = 4; return 0; } };
