// Types, casts, strings, arrays, delegates, exceptions and static constructors.
#include "rtapi.h"
#include "exports.h"
#include <stdlib.h>
#include <unordered_map>
#ifndef __vita__
#include <execinfo.h>
#endif
void rt_heap_init(void*, size_t);
static std::unordered_map<std::string, std::vector<TypeInfo*>> byName;
static std::string plain(TypeInfo* k) { return k->ns[0] ? std::string(k->ns) + "." + k->name : std::string(k->name); }
void rt_init(void* top, size_t heap) { rt_heap_init(top, heap); byName.reserve(n_all_types); for (int i = 0; i < n_all_types; i++) byName[plain(all_types[i])].push_back(all_types[i]);
  static StrLit<0> empty = {{&TI_System_String}, 0, {0}}; SF_System_String.f_Empty = (Obj*)&empty; }
std::string type_full_name(TypeInfo* k) { std::string s = plain(k); if (k->ngargs) { s += "["; for (int i = 0; i < k->ngargs; i++) s += (i ? ",[" : "[") + type_full_name(k->gargs[i]) + "]"; s += "]"; } return s; }
TypeInfo* find_type(const char* ns, const char* name, const char* asmn) { auto it = byName.find(ns && ns[0] ? std::string(ns) + "." + name : std::string(name)); if (it == byName.end()) return nullptr; for (TypeInfo* k : it->second) if (!k->ngargs && (!asmn || !strcmp(k->asmn, asmn))) return k; return nullptr; }

Obj* gc_new(TypeInfo* k) { return gc_alloc(k, (k->flags & TF_VT) ? k->boxoff + k->size : k->size); }
Obj* new_arr_(TypeInfo* k, int64_t n) { if (UNLIKELY(n < 0 || n > 0x7fffffff)) throw_ovf(); Arr* a = (Arr*)gc_alloc(k, ARR_OFF + (size_t)n * k->size); a->len = (uint32_t)n; return a; }
Obj* new_md_(TypeInfo* k, int nd, const int64_t* d) { int64_t n = 1; for (int i = 0; i < nd; i++) { if (d[i] < 0) throw_ovf(); n *= d[i]; } size_t body = (ARR_OFF + (size_t)n * k->size + 7) & ~(size_t)7; Arr* a = (Arr*)gc_alloc(k, body + 4 * nd); a->len = (uint32_t)n; a->dims = (int32_t*)((uint8_t*)a + body); for (int i = 0; i < nd; i++) a->dims[i] = (int32_t)d[i]; return a; }
TypeInfo* arr_type(TypeInfo* e) { if (e->arrOf) return e->arrOf; for (int i = 0; i < n_all_types; i++) { TypeInfo* k = all_types[i]; if ((k->flags & TF_ARR) && k->rank == 1 && k->elem && !k->elem->arrOf) k->elem->arrOf = k; } if (e->arrOf) return e->arrOf;
  // an array type the translated code never names: built from the plain object array
  TypeInfo* o = arr_type(&TI_System_Object); TypeInfo* k = (TypeInfo*)malloc(sizeof(TypeInfo)); *k = *o; std::string* n = new std::string(std::string(e->name) + "[]"); k->name = n->c_str(); k->ns = e->ns; k->asmn = e->asmn; k->elem = e; k->size = (e->flags & TF_VT) ? e->size : sizeof(Obj*); k->typeObj = nullptr; k->arrOf = nullptr; k->itfk = nullptr; TypeInfo** sup = (TypeInfo**)malloc(sizeof(TypeInfo*) * (k->depth + 1)); memcpy(sup, o->supers, sizeof(TypeInfo*) * k->depth); sup[k->depth] = k; k->supers = sup; return e->arrOf = k; }

// strings
Obj* str_new(const char16_t* s, int n) { Str* o = (Str*)gc_alloc(&TI_System_String, STR_OFF + 2 * (size_t)n + 2); o->len = n; if (s) memcpy(o->c, s, 2 * (size_t)n); return o; }
Obj* str_utf8(const char* s, int n) { if (!s) return nullptr; if (n < 0) n = (int)strlen(s); std::u16string u; u.reserve(n); const uint8_t *p = (const uint8_t*)s, *e = p + n; while (p < e) { uint32_t c = *p++; if (c >= 0xf0 && p + 2 < e + 0) { c = (c & 7) << 18 | (p[0] & 63) << 12 | (p[1] & 63) << 6 | (p[2] & 63); p += 3; } else if (c >= 0xe0 && p + 1 < e) { c = (c & 15) << 12 | (p[0] & 63) << 6 | (p[1] & 63); p += 2; } else if (c >= 0xc0 && p < e) { c = (c & 31) << 6 | (p[0] & 63); p++; } if (c >= 0x10000) { c -= 0x10000; u.push_back(0xd800 + (c >> 10)); u.push_back(0xdc00 + (c & 1023)); } else u.push_back((char16_t)c); } return str_new(u.data(), (int)u.size()); }
std::string str_to_utf8(Obj* o) { std::string r; if (!o) return r; Str* s = (Str*)o; r.reserve(s->len + 8); for (int i = 0; i < s->len; i++) { uint32_t c = s->c[i]; if (c >= 0xd800 && c < 0xdc00 && i + 1 < s->len) c = 0x10000 + ((c - 0xd800) << 10) + (s->c[++i] - 0xdc00); if (c < 0x80) r += (char)c; else if (c < 0x800) { r += (char)(0xc0 | c >> 6); r += (char)(0x80 | (c & 63)); } else if (c < 0x10000) { r += (char)(0xe0 | c >> 12); r += (char)(0x80 | (c >> 6 & 63)); r += (char)(0x80 | (c & 63)); } else { r += (char)(0xf0 | c >> 18); r += (char)(0x80 | (c >> 12 & 63)); r += (char)(0x80 | (c >> 6 & 63)); r += (char)(0x80 | (c & 63)); } } return r; }

// types
Obj* type_of(TypeInfo* k) { if (k->typeObj) return k->typeObj; auto* t = (O_System_RuntimeType*)calloc(1, sizeof(O_System_RuntimeType) + sizeof(void*)); t->klass = &TI_System_RuntimeType; t->f__impl.f_value = (intptr_t)k; *(TypeInfo**)((char*)t + sizeof(O_System_RuntimeType)) = k; gc_outside(t); return k->typeObj = t; }
static bool assignable(TypeInfo* a, TypeInfo* b);
static bool variant(TypeInfo* have, TypeInfo* want) { if (have->gdef != want->gdef || !have->gdef) return false; for (int i = 0; i < have->ngargs; i++) { TypeInfo *h = have->gargs[i], *w = want->gargs[i]; if (h == w) continue; if ((h->flags | w->flags) & TF_VT) return false; int g = have->gdef->gvar >> (2 * i) & 3; if (g == 1 ? assignable(h, w) : g == 2 && assignable(w, h)) continue; return false; } return true; }
static int intk(TypeInfo* k) { switch (k->tc) { case 5: case 6: return 1; case 4: case 7: case 8: return 2; case 9: case 10: return 4; case 11: case 12: return 8; } return 0; }
static const ItfEntry* find_itf(TypeInfo* k, TypeInfo* i) { for (int n = 0; n < k->nitfs; n++) if (k->itfs[n].itf == i) return &k->itfs[n]; if (!i->gdef) return nullptr; for (int n = 0; n < k->nitfs; n++) if (variant(k->itfs[n].itf, i)) return &k->itfs[n]; if ((k->flags & TF_ARR) && k->rank == 1) for (int n = 0; n < k->nitfs; n++) { TypeInfo* h = k->itfs[n].itf; if (h->gdef != i->gdef || h->ngargs != 1) continue; TypeInfo *a = h->gargs[0], *b = i->gargs[0]; if (!((a->flags | b->flags) & TF_VT) ? assignable(a, b) : (a->flags & b->flags & TF_VT) && intk(a) && intk(a) == intk(b)) return &k->itfs[n]; } return nullptr; }
bool isinst_slow(TypeInfo* k, TypeInfo* t) { if (t->flags & TF_ITF) { if (k->itfk == t) return true; return find_itf(k, t) != nullptr; } if (t->flags & TF_ARR) { if (!(k->flags & TF_ARR) || k->rank != t->rank) return false; TypeInfo *a = k->elem, *b = t->elem; if (a == b) return true; if ((a->flags | b->flags) & TF_VT) return (a->flags & b->flags & TF_VT) && intk(a) && intk(a) == intk(b); return assignable(a, b); } return k == t || k->depth > t->depth && k->supers[t->depth] == t; }
static bool assignable(TypeInfo* a, TypeInfo* b) { if (a == b || b == &TI_System_Object) return true; if (a->flags & TF_ITF) return (b->flags & TF_ITF) && (variant(a, b) || find_itf(a, b)); if (!a->supers) return false; return isinst_slow(a, b); }
bool type_assignable(TypeInfo* from, TypeInfo* to) { return assignable(from, to); }
void* const* itf_slow(TypeInfo* k, TypeInfo* i) { const ItfEntry* e = find_itf(k, i); if (!e || !e->fns) { LOG("no interface %s on %s", type_full_name(i).c_str(), type_full_name(k).c_str()); throw_ex(&TI_System_InvalidCastException, type_full_name(i).c_str()); } k->itfk = i; k->itfv = e->fns; return e->fns; }
void* unbox_check(Obj* o, TypeInfo* t) { TypeInfo* k = o->klass; if ((k->flags & TF_VT) && k->size == t->size && ((k->flags | t->flags) & TF_ENUM) && intk(k) == intk(t)) return (char*)o + k->boxoff; throw_cast(o, t); }
void run_cctor(TypeInfo* k) { k->inited = 1; if (k->cctor) k->cctor(); }
Obj* new_delegate(TypeInfo* k, Obj* target, void* fn) { auto* d = (O_System_MulticastDelegate*)gc_new(k); d->f_method_ptr = (intptr_t)fn; d->f_m_target = target; return d; }
const MethodMeta* find_method(TypeInfo* k, const char* n) { for (; k; k = k->base) { int lo = 0, hi = k->nmethods; while (lo < hi) { int m = (lo + hi) / 2, c = strcmp(k->methods[m].name, n); if (!c) return &k->methods[m]; if (c < 0) lo = m + 1; else hi = m; } } return nullptr; }
const FieldMeta* find_field(TypeInfo* k, const char* n) { for (int i = 0; i < k->nfields; i++) if (!strcmp(k->fields[i].name, n)) return &k->fields[i]; return nullptr; }

// exceptions
#ifndef __vita__
static void* lastBt[48]; static int lastN; static Obj* lastEx;
void print_trace_for(Obj* ex) { if (ex != lastEx) return; char** s = backtrace_symbols(lastBt, lastN); int shown = 0; for (int i = 0; i < lastN && shown < 16; i++) { char* a = strchr(s[i], '('); if (!a) continue; char* e = strpbrk(a, "+)"); std::string n(a + 1, e); if (n.empty() || n == "main" || n[0] == '_' && n[1] == 'Z') continue; fprintf(stderr, "      at %s\n", n.c_str()); shown++; } free(s); }
#else
void print_trace_for(Obj*) {}
#endif
void throw_(Obj* o) { if (!o) throw_null();
#ifndef __vita__
  lastN = backtrace(lastBt, 48); lastEx = o;
#endif
  throw ManagedEx{o}; }
void rethrow_(Obj* o) { throw ManagedEx{o}; }
void throw_ex(TypeInfo* k, const char* msg) { Obj* o = gc_new(k); ((O_System_Exception*)o)->f__message = str_utf8(msg); throw_(o); }
void throw_null() { throw_ex(&TI_System_NullReferenceException, "null reference"); }
void throw_range() { throw_ex(&TI_System_IndexOutOfRangeException, "index out of range"); }
void throw_cast(Obj* o, TypeInfo* t) { throw_ex(&TI_System_InvalidCastException, (type_full_name(o->klass) + " is not a " + type_full_name(t)).c_str()); }
void throw_div0() { throw_ex(&TI_System_DivideByZeroException, "division by zero"); }
void throw_ovf() { throw_ex(&TI_System_OverflowException, "overflow"); }
void not_supported(const char* w) { throw_ex(&TI_System_NotSupportedException, w); }
void missing_native(const char* n) { LOG("[missing] %s", n); }
std::string ex_text(Obj* ex) { std::string s = type_full_name(ex->klass); Obj* m = ((O_System_Exception*)ex)->f__message; if (m) s += ": " + str_to_utf8(m); if (Obj* in = ((O_System_Exception*)ex)->f__innerException) s += " <- " + ex_text(in); return s; }
