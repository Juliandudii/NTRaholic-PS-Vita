// Reading Unity's serialized data: little-endian values, 4-byte alignment.
#pragma once
#include <stdint.h>
#include <string.h>
#include <string>
#include <vector>
#include <utility>
struct V2 { float x, y; }; struct V3 { float x, y, z; }; struct V4 { float x, y, z, w; }; struct M44 { float m[16]; }; // m[col * 4 + row]
struct PP { int32_t f = 0; int64_t p = 0; explicit operator bool() const { return p != 0; } }; // file index + object id
struct Blob { const uint8_t* p = nullptr; uint32_t n = 0; }; // points into the buffer that is being read
struct Rd {
  const uint8_t *b, *p, *e; bool bad = false;
  Rd(const uint8_t* d, size_t n) : b(d), p(d), e(d + n) {}
  void al() { p = b + (((p - b) + 3) & ~(size_t)3); if (p > e) p = e; }
  bool has(size_t n) { if ((size_t)(e - p) < n) { bad = true; p = e; return false; } return true; }
  template <class T> T get() { T v{}; if (has(sizeof(T))) { memcpy((void*)&v, p, sizeof(T)); p += sizeof(T); } return v; }
  uint32_t count(size_t min = 1) { uint32_t n = get<uint32_t>(); if ((uint64_t)n * min > (uint64_t)(e - p)) { bad = true; p = e; return 0; } return n; }
  std::string str() { uint32_t n = count(); std::string s((const char*)p, n); p += n; al(); return s; }
  Blob blob() { uint32_t n = count(); Blob r{p, n}; p += n; return r; }
};
template <class T> static inline void rd(Rd& r, T& v) { v = r.get<T>(); }
static inline void rd(Rd& r, bool& v) { v = r.get<uint8_t>() != 0; }
static inline void rd(Rd& r, PP& v) { v.f = r.get<int32_t>(); v.p = r.get<int64_t>(); }
static inline void rd(Rd& r, std::string& v) { v = r.str(); }
