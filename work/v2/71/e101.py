import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
# the memory manager: a moment after the marking in which others may look at the marks
sub('runtime/gc.cpp','static std::vector<void (*)()> marks;','static std::vector<void (*)()> marks, marked;')
sub('runtime/gc.cpp','for (auto f : marks) f(); scan_stack(); drain();','for (auto f : marks) f(); scan_stack(); drain(); for (auto f : marked) { f(); drain(); }')
sub('runtime/gc.cpp','void gc_on_mark(void (*fn)()) { marks.push_back(fn); }','void gc_on_mark(void (*fn)()) { marks.push_back(fn); }\nvoid gc_on_marked(void (*fn)()) { marked.push_back(fn); } bool gc_marked(Obj* o) { return tst(o); } void gc_spread() { drain(); }')
sub('runtime/rtapi.h','void gc_on_mark(void (*fn)());','void gc_on_mark(void (*fn)()); void gc_on_marked(void (*fn)()); // the second kind is called when everything in use is marked: gc_marked() tells whether an object stays, gc_mark() with gc_spread() keeps one after all\nbool gc_marked(Obj* o); void gc_spread();')
# native objects that nobody can find again once the last reference is gone
sub('engine/engine.h','bool loaded = true, dead = false, asset = false; uint8_t hide = 0;','bool loaded = true, dead = false, asset = false; uint8_t hide = 0; bool loose = false, used = false; /* loose: made while the game runs, or left over from a place\'s file; goes when nothing refers to it, see free_unused() */')
sub('engine/objects.cpp','static void mark_objects() { for (size_t i = 0, n = g_objs.size(); i < n; i++) { if (i + 8 < n && g_objs[i + 8]) __builtin_prefetch(&g_objs[i + 8]->m); UObj* o = g_objs[i]; if (o && o->m) gc_mark(o->m); }','static bool sorting; static std::vector<UObj*> loose, news;\nstatic void mark_objects() { for (size_t i = 0, n = g_objs.size(); i < n; i++) { if (i + 8 < n && g_objs[i + 8]) __builtin_prefetch(&g_objs[i + 8]->m); UObj* o = g_objs[i]; if (o && o->m && !(sorting && o->loose)) gc_mark(o->m); }')
sub('engine/objects.cpp','void objects_init() { gc_on_mark(mark_objects); }','''// What Unity does at every change of place (Resources.UnloadUnusedAssets), for the objects that can't be read from a file again: materials and meshes the game made, and what a place's file holds besides its GameObjects.
// They stay as long as a script or an object of the engine refers to them.
static void in_use(UObj*& r) { if (r && r->loose && !r->used) { r->used = true; news.push_back(r); } }
static void sort_loose() { if (!sorting) return; news.clear(); for (UObj* o : g_objs) if (o && !o->loose) o->refs(in_use);
  for (;;) { for (UObj* o : loose) if (!o->used && o->m && gc_marked(o->m)) { o->used = true; news.push_back(o); } if (news.empty()) break; while (!news.empty()) { UObj* o = news.back(); news.pop_back(); if (o->m) gc_mark(o->m); o->refs(in_use); } gc_spread(); } }
int free_unused() { loose.clear(); for (UObj* o : g_objs) if (o && o->loose) { o->used = false; loose.push_back(o); } sorting = true; gc_collect(true); sorting = false; int n = 0; for (UObj* o : loose) if (!o->used) { o->m = nullptr; /* its C# side is already gone */ forget(o); n++; } loose.clear(); if (n) bury(true); return n; }
void objects_init() { gc_on_mark(mark_objects); gc_on_marked(sort_loose); }''')
sub('engine/objects.cpp','n->dead = n->asset = false; n->loaded = true;','n->dead = n->asset = n->used = false; n->loose = o->cls == C_Material || o->cls == C_Mesh; n->loaded = true;')
s=open(P+'engine/misc.cpp').read(); assert s.count('void free_unused() {}')==1; s=s.replace('void free_unused() {}',''); open(P+'engine/misc.cpp','w').write(s)
sub('engine/loop.cpp','void free_unused(); std::vector<uint8_t> parts_mask','int free_unused(); std::vector<uint8_t> parts_mask')
sub('engine/loop.cpp','for (int i = 0; i < 1; i++) gc_collect(true); free_unused(); stand_drop(); tex_idle();','stand_drop(); const int gone = free_unused(); tex_idle();')
sub('engine/loop.cpp','o->sf = nullptr; } // objects of a scene are not found through the file again','o->sf = nullptr; if (o->cls == C_Material || o->cls == C_Mesh || o->cls == C_Mono && !((Mono*)o)->go) o->loose = true; } // objects of a scene are not found through the file again')
for a in ('m->queue = q->queue; init_props(m); attach(o, m, C_Material);','m->sh = NZ<Shader>(s); init_props(m); attach(o, m, C_Material);'): sub('engine/gfx.cpp',a,a+' m->loose = true;')
sub('engine/gfx.cpp','adopt(m, C_Material, &TI_UnityEngine_Material); r->mats[0] = m; r->ownMat = true;','adopt(m, C_Material, &TI_UnityEngine_Material); m->loose = true; r->mats[0] = m; r->ownMat = true;')
sub('engine/gfx.cpp','m->sub.resize(1); attach(o, m, C_Mesh);','m->sub.resize(1); attach(o, m, C_Mesh); m->loose = true;')
# the shapes of a text go with it
sub('engine/text.cpp','float zoom = 1; bool measure = false; };','float zoom = 1; bool measure = false; Obj* owner = nullptr; };')
sub('engine/text.cpp','intptr_t U(TextGenerator_Internal_Create)() { return (intptr_t) new Gen; } void U(TextGenerator_Internal_Destroy)(intptr_t p) { delete (Gen*)p; }','''static std::vector<Gen*> gens; // C# would give these back in its finalizers, which this port doesn't run: they go as soon as their generator isn't in use any more
static void drop_gens() { size_t k = 0; for (Gen* g : gens) if (g->owner && !gc_marked(g->owner)) delete g; else gens[k++] = g; gens.resize(k); }
intptr_t U(TextGenerator_Internal_Create)() { if (gens.capacity() == 0) { gens.reserve(4096); gc_on_marked(drop_gens); } gens.push_back(new Gen); return (intptr_t)gens.back(); } void U(TextGenerator_Internal_Destroy)(intptr_t p) { gens.erase(std::remove(gens.begin(), gens.end(), (Gen*)p), gens.end()); delete (Gen*)p; }''')
sub('engine/text.cpp','  Gen* g = (Gen*)((O_UnityEngine_TextGenerator*)self)->f_m_Ptr; FontN* f = NZ<FontN>(font);','  Gen* g = (Gen*)((O_UnityEngine_TextGenerator*)self)->f_m_Ptr; if (g) g->owner = self; FontN* f = NZ<FontN>(font);')
print('ok')
