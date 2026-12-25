// What the engine side sees of the managed runtime.
#pragma once
#include "rt.h"
#include <string>
#include <vector>
#include <functional>
#include <stdio.h>
#ifdef __vita__
void vita_log(const char* fmt, ...) __attribute__((format(printf, 1, 2)));
#define LOG(...) vita_log(__VA_ARGS__)
#else
#define LOG(...) (fprintf(stderr, __VA_ARGS__), fputc('\n', stderr))
#endif
void rt_init(void* stack_top, size_t heap_bytes);
void gc_collect(bool from_loop); void gc_ahead(); bool gc_wanted(bool black = false); size_t gc_live_bytes(); size_t gc_since_bytes(); /* handed out since the last collection */ size_t gc_used_blocks();
void gc_root(Obj** p); void gc_mark(Obj* o);           // gc_mark may only be called from a root callback
void gc_on_mark(void (*fn)()); void gc_on_marked(void (*fn)()); // the second kind is called when everything in use is marked: gc_marked() tells whether an object stays, gc_mark() with gc_spread() keeps one after all
bool gc_marked(Obj* o); void gc_spread(); void gc_outside(Obj* o); // an object that doesn't lie in the managed memory, but refers to some that do
Obj* str_new(const char16_t* s, int n); Obj* str_utf8(const char* s, int n = -1); std::string str_to_utf8(Obj* s); static inline Str* S_(Obj* s) { return (Str*)s; }
TypeInfo* find_type(const char* ns, const char* name, const char* asmn = nullptr); std::string type_full_name(TypeInfo* k); TypeInfo* arr_type(TypeInfo* elem);
static inline TypeInfo* type_info(Obj* runtimeType) { return *(TypeInfo**)((char*)runtimeType + runtimeType->klass->size); }
NORET void throw_ex(TypeInfo* k, const char* msg); std::string ex_text(Obj* ex); void print_trace_for(Obj* ex);
const MethodMeta* find_method(TypeInfo* k, const char* name); const FieldMeta* find_field(TypeInfo* k, const char* name);
template <class T> static inline T* arr_data(Obj* a) { return (T*)((Arr*)a)->data; }
std::string persistent_dir(); bool file_write(const std::string& path, std::string data); bool file_read(const std::string& path, std::string& out); bool file_older(const std::string& path, std::string& out); /* what it held before, when its content makes no sense */ extern std::string (*g_saveMore)(); extern void (*g_loadMore)(const std::string&); /* what the port keeps in a save besides the game's own state (bcl.cpp) */ // engine/disk.cpp
// List<T>: same layout for every T
struct ListObj : Obj { Obj* items; int32_t size, version; Obj* sync; };
