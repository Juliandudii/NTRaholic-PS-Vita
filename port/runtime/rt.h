// Core of the managed runtime: object layout, type descriptions and the small helpers the translated code calls.
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <math.h>
#include <initializer_list>
#define LIKELY(x) __builtin_expect(!!(x), 1)
#define UNLIKELY(x) __builtin_expect(!!(x), 0)
#define NORET [[noreturn]] __attribute__((cold, noinline))

struct TypeInfo;
struct Obj { TypeInfo* klass; };
struct ItfEntry { TypeInfo* itf; void* const* fns; };
struct EnumVal { const char* name; int64_t v; };
// kinds of serialized field data
enum FK : uint8_t { FK_I1, FK_U1, FK_I2, FK_U2, FK_I4, FK_U4, FK_I8, FK_U8, FK_R4, FK_R8, FK_STR, FK_PPTR, FK_CLASS, FK_STRUCT, FK_ARR, FK_LIST, FK_F2, FK_F3, FK_F4, FK_F6, FK_F16, FK_CURVE, FK_GRAD, FK_ROFF, FK_STYLE, FK_NONE };
struct FieldMeta { const char* name; TypeInfo* type; TypeInfo* etype; uint32_t off; uint8_t kind, ekind; };
struct MethodMeta { const char* name; void* fn; TypeInfo* p0; uint8_t np, flags; }; // flags: 1 static, 2 returns an object
enum : uint32_t { TF_VT = 1, TF_ENUM = 2, TF_ITF = 4, TF_ARR = 8, TF_ABSTRACT = 16, TF_OPEN = 32, TF_DELEGATE = 64, TF_PTR = 128, TF_SEALED = 256, TF_UOBJ = 512, TF_ALLOC = 1024 };
struct TypeInfo {
  const char *asmn, *ns, *name; TypeInfo *base, *elem, *gdef; TypeInfo* const* gargs; TypeInfo* const* supers; const ItfEntry* itfs; void* const* vt; const uint32_t* refs;
  void (*cctor)(); const EnumVal* en; const FieldMeta* fields; const MethodMeta* methods; TypeInfo* const* req; void (*ctor)(Obj*);
  uint32_t size, boxoff, flags, gvar; uint16_t ngargs, depth, nitfs, nrefs, nen, nfields, nmethods, nreq; uint8_t rank, tc; uint8_t inited;
  TypeInfo* itfk; void* const* itfv; Obj* typeObj; TypeInfo* arrOf; void* user; // mutable caches
};
struct Arr : Obj { uint32_t len; int32_t* dims; alignas(8) uint8_t data[1]; };
#define ARR_OFF offsetof(Arr, data)
template <int N> struct StrLit { Obj h; int32_t len; char16_t c[N + 1]; };
struct Str : Obj { int32_t len; char16_t c[1]; };
#define STR_OFF offsetof(Str, c)
template <class T> struct Box : Obj { T v; };
struct ManagedEx { Obj* obj; };

NORET void throw_null(); NORET void throw_range(); NORET void throw_cast(Obj* o, TypeInfo* t); NORET void throw_div0(); NORET void throw_ovf(); NORET void not_supported(const char* what); NORET void throw_(Obj* o); NORET void rethrow_(Obj* o);
Obj* gc_new(TypeInfo* k); Obj* gc_alloc(TypeInfo* k, size_t size); Obj* new_arr_(TypeInfo* k, int64_t n); Obj* new_md_(TypeInfo* k, int nd, const int64_t* d);
void run_cctor(TypeInfo* k); Obj* type_of(TypeInfo* k); Obj* new_delegate(TypeInfo* k, Obj* target, void* fn); void* const* itf_slow(TypeInfo* k, TypeInfo* itf); bool isinst_slow(TypeInfo* k, TypeInfo* t); void* unbox_check(Obj* o, TypeInfo* t); void missing_native(const char* name);

#define CC(ti) do { if (UNLIKELY(!(ti).inited)) run_cctor(&(ti)); } while (0)
static inline Obj* NN(Obj* o) { if (UNLIKELY(!o)) throw_null(); return o; }
static inline Obj* NEW(TypeInfo* k) { return gc_new(k); }
static inline int32_t LEN(Obj* a) { return *(const int32_t*)((const char*)a + offsetof(Arr, len)); } /* of a text as well, which may lie at any multiple of 4 */
template <class N> static inline Obj* new_arr(TypeInfo* k, N n) { return new_arr_(k, (int64_t)n); }
template <class... I> static inline Obj* new_md(TypeInfo* k, I... i) { int64_t d[] = {(int64_t)i...}; return new_md_(k, sizeof...(i), d); }
template <class T, class I> static inline T* EL(Obj* a, I i) { Arr* r = (Arr*)a; if (UNLIKELY(!r)) throw_null(); if (UNLIKELY((uint64_t)(int64_t)i >= r->len)) throw_range(); return (T*)r->data + i; }
template <class T> static inline T* EL(Obj* a, int32_t i) { Arr* r = (Arr*)a; if (UNLIKELY(!r)) throw_null(); if (UNLIKELY((uint32_t)i >= r->len)) throw_range(); return (T*)r->data + i; }
template <class... I> static inline void* MD(Obj* a, size_t es, I... i) { Arr* r = (Arr*)NN(a); int32_t d[] = {(int32_t)i...}; size_t at = 0; for (size_t k = 0; k < sizeof...(i); k++) { if (UNLIKELY((uint32_t)d[k] >= (uint32_t)r->dims[k])) throw_range(); at = at * r->dims[k] + d[k]; } return r->data + at * es; }
template <class T> static inline Obj* BOX(TypeInfo* k, T v) { Box<T>* b = (Box<T>*)gc_new(k); b->v = v; return b; }
static inline intptr_t UNBOX_ADR(Obj* o, TypeInfo* t) { if (UNLIKELY(!o)) throw_null(); if (LIKELY(o->klass == t)) return (intptr_t)o + t->boxoff; return (intptr_t)unbox_check(o, t); }
static inline bool is_a(TypeInfo* k, TypeInfo* t) { if (k == t) return true; if (!(t->flags & (TF_ITF | TF_ARR))) return k->depth > t->depth && k->supers[t->depth] == t; return isinst_slow(k, t); }
static inline Obj* isinst_(Obj* o, TypeInfo* t) { return o && is_a(o->klass, t) ? o : nullptr; }
static inline Obj* castclass_(Obj* o, TypeInfo* t) { if (o && UNLIKELY(!is_a(o->klass, t))) throw_cast(o, t); return o; }
static inline void* const* itf_(Obj* o, TypeInfo* i) { TypeInfo* k = o->klass; return LIKELY(k->itfk == i) ? k->itfv : itf_slow(k, i); }
static inline void init_array(Obj* a, const void* d, size_t n) { memcpy(((Arr*)a)->data, d, n); }

template <class T> static inline T ZV() { return T{}; }
template <class T, class S> static inline T RE(S s) { T t{}; memcpy((void*)&t, (const void*)&s, sizeof(T) < sizeof(S) ? sizeof(T) : sizeof(S)); return t; }
template <class T> static inline T RDU(intptr_t p) { T t; memcpy((void*)&t, (const void*)p, sizeof(T)); return t; }
template <class T> static inline void WRU(intptr_t p, T v) { memcpy((void*)p, (const void*)&v, sizeof(T)); }
// float to integer: out-of-range values give the same result as on the PC
static inline int32_t f2i(double v) { return v > -2147483649.0 && v < 2147483648.0 ? (int32_t)v : INT32_MIN; }
static inline int32_t f2i(float v) { return v >= -2147483648.0f && v < 2147483648.0f ? (int32_t)v : INT32_MIN; }
static inline int64_t f2l(double v) { return v >= -9223372036854775808.0 && v < 9223372036854775808.0 ? (int64_t)v : INT64_MIN; }
static inline int32_t f2u(double v) { return v >= 0 && v < 4294967296.0 ? (int32_t)(uint32_t)v : (int32_t)f2l(v); }
static inline int64_t f2ul(double v) { return v < 9223372036854775808.0 ? f2l(v) : (int64_t)(uint64_t)v; }
template <class T> static inline T idiv(T a, T b) { if (UNLIKELY(!b)) throw_div0(); if (UNLIKELY(b == -1)) return (T)-a; return a / b; }
template <class T> static inline T irem(T a, T b) { if (UNLIKELY(!b)) throw_div0(); if (UNLIKELY(b == -1)) return 0; return a % b; }

template <class T, int S = sizeof(T)> struct Uns { typedef uint64_t t; }; template <class T> struct Uns<T, 4> { typedef uint32_t t; };
template <class T> static inline T udiv(T a, T b) { typedef typename Uns<T>::t U; if (UNLIKELY(!b)) throw_div0(); return (T)((U)a / (U)b); }
template <class T> static inline T urem(T a, T b) { typedef typename Uns<T>::t U; if (UNLIKELY(!b)) throw_div0(); return (T)((U)a % (U)b); }
template <class T, class A, class B> static inline T add_ovf(A a, B b) { T r; if (UNLIKELY(__builtin_add_overflow((T)a, (T)b, &r))) throw_ovf(); return r; }
template <class T, class A, class B> static inline T sub_ovf(A a, B b) { T r; if (UNLIKELY(__builtin_sub_overflow((T)a, (T)b, &r))) throw_ovf(); return r; }
template <class T, class A, class B> static inline T mul_ovf(A a, B b) { T r; if (UNLIKELY(__builtin_mul_overflow((T)a, (T)b, &r))) throw_ovf(); return r; }
template <class D, class S> static inline D ovf(S v) { D r; if (UNLIKELY(__builtin_add_overflow(v, (S)0, &r))) throw_ovf(); return r; }
template <class D> static inline D ovf(double v) { D r = (D)f2l(v); if (UNLIKELY(v != v || (double)r != trunc(v))) throw_ovf(); return r; }
template <class D> static inline D ovf(float v) { return ovf<D>((double)v); }
#define NANF (__builtin_nanf(""))
#define NAND (__builtin_nan(""))
#define INFF (__builtin_inff())
#define INFD (__builtin_inf())
constexpr size_t mx_(std::initializer_list<size_t> l) { size_t m = 1; for (size_t v : l) if (v > m) m = v; return m; }

// tables written by the translator
struct StaticRange { void* p; uint32_t size; };
struct InitMethod { void (*fn)(); int when; };
extern "C" { extern TypeInfo* const all_types[]; extern const int n_all_types; extern const StaticRange all_statics[]; extern const int n_all_statics; extern const InitMethod init_methods[]; extern const int n_init_methods; }
