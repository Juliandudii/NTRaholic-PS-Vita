// Objects, components, activation, cloning and destruction.
#include "engine.h"
#include <typeinfo>
#include <deque>
std::vector<UObj*> g_objs; static std::deque<int> freeIds; std::vector<Transform*> g_roots; static std::vector<UObj*> grave; static std::vector<std::pair<float, UObj*>> later; // time left, object
// two lists that spare the searches through all objects: the scripts of every class, and the things of every name
static std::unordered_map<TypeInfo*, std::vector<Mono*>> byClass; const std::vector<Mono*>& monos_of(TypeInfo* k) { return byClass[k]; }
static GameObject* byName[4096]; static uint32_t name_key(const char* s, size_t n) { uint32_t h = 2166136261u; for (size_t i = 0; i < n; i++) h = (h ^ (uint8_t)s[i]) * 16777619u; return h ^ h >> 15; }
static void go_unnamed(GameObject* g) { if (!g->listed) return; (g->samePrev ? g->samePrev->sameNext : byName[g->nameKey & 4095]) = g->sameNext; if (g->sameNext) g->sameNext->samePrev = g->samePrev; g->sameNext = g->samePrev = nullptr; g->listed = false; }
int g_names, g_moves, g_parts; void go_named(GameObject* g) { uint32_t k = name_key(g->name.data(), g->name.size()); if (g->listed && g->nameKey == k) return; go_unnamed(g); g->nameKey = k; GameObject*& b = byName[k & 4095]; g->sameNext = b; if (b) b->samePrev = g; b = g; g->listed = true; }
void each_class(const std::function<void(TypeInfo*, const std::vector<Mono*>&)>& f) { for (auto& k : byClass) if (!k.second.empty()) f(k.first, k.second); }
static std::vector<Mono*>::iterator place_of(std::vector<Mono*>& v, uint32_t born) { return std::lower_bound(v.begin(), v.end(), born, [](Mono* m, uint32_t i) { return m->born < i; }); }
static void script_in(Mono* m) { byClass[m->mt].push_back(m); /* the youngest */ } static void script_out(Mono* m) { auto& v = byClass[m->mt]; auto i = place_of(v, m->born); if (i != v.end() && *i == m) v.erase(i); }
void adopt(UObj* o, int cls, TypeInfo* mt) { o->cls = (uint16_t)cls; o->mt = mt; int i; if (freeIds.size() > 4096) { i = freeIds.front(); freeIds.pop_front(); } else { i = (int)g_objs.size(); g_objs.push_back(nullptr); } g_objs[i] = o; o->id = i * 2 + 2; static uint32_t births; o->born = ++births; if (cls == C_Mono) script_in((Mono*)o); else if (cls == C_GameObject && !((GameObject*)o)->name.empty()) go_named((GameObject*)o); }
std::vector<GameObject*> gos_named(const char* name) { std::vector<GameObject*> v; size_t n = strlen(name); uint32_t k = name_key(name, n); for (GameObject* g = byName[k & 4095]; g; g = g->sameNext) if (g->nameKey == k && g->name == name) v.push_back(g); std::sort(v.begin(), v.end(), [](GameObject* a, GameObject* b) { return a->born < b->born; }); return v; }
UObj* by_id(int id) { int i = id / 2 - 1; return i >= 0 && i < (int)g_objs.size() ? g_objs[i] : nullptr; }
void forget(UObj* o) { if (o->dead) return; o->dead = true; if (o->cls == C_Mono) { invoke_forget(o); script_out((Mono*)o); } else if (o->cls == C_GameObject) go_unnamed((GameObject*)o); if (o->m) ((O_UnityEngine_Object*)o->m)->f_m_CachedPtr = 0; int i = o->id / 2 - 1; g_objs[i] = nullptr; freeIds.push_back(i); if (o->sf) { int k = o->sf->find(o->pid); if (k >= 0 && o->sf->inst[k] == o) o->sf->inst[k] = nullptr; } grave.push_back(o); }
// destroyed objects stay readable (dead == true) until a cleaning pass has cleared every reference to them
static size_t shrunk; void loop_scrub(); void l2d_scrub(); void anim_scrub(); static void drop_dead(UObj*& r) { if (r && r->dead) r = nullptr; }
void bury(bool all = false) {
  for (; shrunk < grave.size(); shrunk++) { grave[shrunk]->m = nullptr; grave[shrunk]->shrink(); } if (grave.empty() || (!all && grave.size() < 6000)) return;
  for (size_t i = 0; i < g_objs.size(); i++) if (UObj* o = g_objs[i]) { o->refs(drop_dead); o->scrub(); } later.erase(std::remove_if(later.begin(), later.end(), [](auto& l) { return l.second->dead; }), later.end()); loop_scrub(); l2d_scrub(); anim_scrub(); for (UObj* o : grave) delete o; grave.clear(); shrunk = 0; }
static bool sorting; static std::vector<UObj*> loose, news;
static void mark_objects() { for (size_t i = 0, n = g_objs.size(); i < n; i++) { if (i + 8 < n && g_objs[i + 8]) __builtin_prefetch(&g_objs[i + 8]->m); UObj* o = g_objs[i]; if (o && o->m && !(sorting && o->loose)) gc_mark(o->m); } for (size_t i = shrunk; i < grave.size(); i++) if (grave[i]->m) gc_mark(grave[i]->m); }
// What Unity does at every change of place (Resources.UnloadUnusedAssets), for the objects that can't be read from a file again: materials and meshes the game made, and what a place's file holds besides its GameObjects.
// They stay as long as a script or an object of the engine refers to them.
static void in_use(UObj*& r) { if (r && r->loose && !r->used) { r->used = true; news.push_back(r); } }
static void sort_loose() { if (!sorting) return; news.clear(); for (UObj* o : g_objs) if (o && !o->loose) o->refs(in_use);
  for (;;) { for (UObj* o : loose) if (!o->used && o->m && gc_marked(o->m)) { o->used = true; news.push_back(o); } if (news.empty()) break; while (!news.empty()) { UObj* o = news.back(); news.pop_back(); if (o->m) gc_mark(o->m); o->refs(in_use); } gc_spread(); } }
int free_unused() { loose.clear(); for (UObj* o : g_objs) if (o && o->loose) { o->used = false; loose.push_back(o); } sorting = true; gc_collect(true); sorting = false; int n = 0; for (UObj* o : loose) if (!o->used) { o->m = nullptr; /* its C# side is already gone */ forget(o); n++; } loose.clear(); if (n) bury(true); return n; }
void objects_init() { gc_on_mark(mark_objects); gc_on_marked(sort_loose); }
Obj* W(UObj* o) { if (!o || o->dead) return nullptr; if (o->m) return o->m; Obj* m = gc_new(o->mt); ((O_UnityEngine_Object*)m)->f_m_CachedPtr = (intptr_t)o; o->m = m; if (o->cls == C_Mono && o->mt->ctor) guard("constructor", [&] { CC(*o->mt); o->mt->ctor(m); }); return m; }

// ---- calling scripts
static const char* const msgNames[M_COUNT] = {"Awake", "Start", "OnEnable", "OnDisable", "OnDestroy", "Update", "LateUpdate", "FixedUpdate", "OnRectTransformDimensionsChange", "OnTransformParentChanged", "OnBeforeTransformParentChanged", "OnTransformChildrenChanged", "OnCanvasGroupChanged", "OnCanvasHierarchyChanged", "OnDidApplyAnimationProperties", "OnAfterDeserialize", "OnTriggerEnter2D", "OnTriggerExit2D", "OnTriggerStay2D", "OnCollisionEnter2D", "OnCollisionExit2D", "OnCollisionStay2D", "OnMouseDown", "OnMouseUp", "OnMouseEnter", "OnMouseExit", "OnMouseOver", "OnMouseDrag", "OnMouseUpAsButton", "OnApplicationQuit", "OnBecameVisible", "OnBecameInvisible"};
ScriptInfo* script_info(TypeInfo* k) { if (k->user) return (ScriptInfo*)k->user; ScriptInfo* s = new ScriptInfo; for (int i = 0; i < M_COUNT; i++) { const MethodMeta* m = find_method(k, msgNames[i]); s->m[i] = m && m->fn && !(m->flags & 1) && (m->np == 0 || (m->np == 1 && i >= M_TriggerEnter && i <= M_CollStay)) ? m : nullptr; } k->user = s; return s; }
void guard(const char* what, const std::function<void()>& f) { try { f(); } catch (ManagedEx& e) { static std::unordered_map<std::string, int> seen; std::string t = std::string(what) + ": " + ex_text(e.obj); int n = ++seen[t]; if (n <= 3) { LOG("[exception] %s", t.c_str()); print_trace_for(e.obj); } } }
static void where_name(char* b, size_t n, Obj* o, const MethodMeta* m) { snprintf(b, n, "%s.%s", type_full_name(o->klass).c_str(), m->name); }
bool call0(Comp* self, Obj* o, const MethodMeta* m) { return call1(self, o, m, nullptr); }
bool call1(Comp* self, Obj* o, const MethodMeta* m, Obj* arg) {
  try { Obj* r = nullptr; if (m->flags & 1) { ((void (*)())m->fn)(); return true; }
    if (m->np == 0) { if (m->flags & 2) r = ((Obj * (*)(Obj*)) m->fn)(o); else ((void (*)(Obj*))m->fn)(o); }
    else if (m->p0->flags & TF_VT) { if (!arg) { char b[200]; where_name(b, 200, o, m); LOG("%s wants a value argument", b); return false; } void* v = (char*)arg + arg->klass->boxoff; if (m->p0->tc == 13) ((void (*)(Obj*, float))m->fn)(o, *(float*)v); else if (m->p0->size == 1) ((void (*)(Obj*, uint8_t))m->fn)(o, *(uint8_t*)v); else if (m->p0->size == 4) ((void (*)(Obj*, int32_t))m->fn)(o, *(int32_t*)v); else LOG("argument kind not supported in %s", m->name); }
    else { if (m->flags & 2) r = ((Obj * (*)(Obj*, Obj*)) m->fn)(o, arg); else ((void (*)(Obj*, Obj*))m->fn)(o, arg); }
    if (r && self && isinst_(r, &TI_System_Collections_IEnumerator)) co_start((Mono*)self, r); return true; }
  catch (ManagedEx& e) { char b[200]; where_name(b, 200, o, m); static std::unordered_map<std::string, int> seen; std::string t = std::string(b) + ": " + ex_text(e.obj); if (++seen[t] <= 3) { LOG("[exception] %s", t.c_str()); print_trace_for(e.obj); } return false; } }
void send(GameObject* g, Msg m, Obj* arg) { for (size_t i = 0; i < g->comps.size(); i++) { Comp* c = g->comps[i]; if (c->cls != C_Mono || !c->m || c->dead) continue; Mono* q = (Mono*)c; if (!q->awake) continue; if (const MethodMeta* f = script_info(c->mt)->m[m]) call1(c, c->m, f, arg); } }
void send_down(Transform* t, Msg m) { send(t->go, m); for (size_t i = 0; i < t->kids.size(); i++) if (t->kids[i]->go->active) send_down(t->kids[i], m); }

// ---- switching components and game objects on and off
static void comp_on(Comp* c) { if (c->on || c->dead || !c->enabled || !c->go->active) return; c->on = true; if (c->cls != C_Mono) { c->on_enable(); return; } Mono* m = (Mono*)c; if (!m->awake) return; if (auto f = script_info(c->mt)->m[M_OnEnable]) call0(c, c->m, f); if (c->on && !c->dead) script_listen(m, true); }
static void comp_off(Comp* c) { if (!c->on) return; c->on = false; if (c->cls != C_Mono) { c->on_disable(); return; } Mono* m = (Mono*)c; script_listen(m, false); if (m->awake) if (auto f = script_info(c->mt)->m[M_OnDisable]) call0(c, c->m, f); }
static void comp_awake(Comp* c) { if (c->dead || !c->go->active) return; if (c->cls == C_Mono) { Mono* m = (Mono*)c; W(m); if (!m->awake) { m->awake = true; if (auto f = script_info(c->mt)->m[M_Awake]) call0(c, c->m, f); } } comp_on(c); }
void comp_enabled(Comp* c, bool e) { if (c->enabled == e) return; c->enabled = e; if (e) { if (c->go && c->go->active) comp_on(c); } else comp_off(c); }
static void flags(Transform* t, bool a, std::vector<GameObject*>& ch) { GameObject* g = t->go; bool n = a && g->self; if (n == g->active) return; g->active = n; ch.push_back(g); for (Transform* k : t->kids) flags(k, n, ch); }
int g_woken; /* parts that were switched on in this picture */ static void wake(std::vector<GameObject*>& ch, bool sorted, bool byId = false) { // a scene wakes its scripts by execution order, then in file order
  std::vector<Comp*> l; for (GameObject* g : ch) for (Comp* c : g->comps) l.push_back(c); if (sorted) std::stable_sort(l.begin(), l.end(), [byId](Comp* a, Comp* b) { auto o = [](Comp* c) { return c->cls == C_Mono ? script_info(c->mt)->order : -100000; }; int x = o(a), y = o(b); return x != y ? x < y : byId && a->cls == C_Mono && a->pid < b->pid; });
  g_woken += (int)l.size(); for (Comp* c : l) if (!c->dead) comp_awake(c); }
void refresh_active(GameObject* g) { if (!g->inScene) return; std::vector<GameObject*> ch; bool a = !g->tr->parent || g->tr->parent->go->active; bool n = a && g->self; if (n == g->active) return; flags(g->tr, a, ch); if (n) wake(ch, false); else for (GameObject* x : ch) { for (size_t i = 0; i < x->comps.size(); i++) comp_off(x->comps[i]); for (Comp* c : x->comps) if (c->cls == C_Mono) co_stop_all(c); } }
void set_active(GameObject* g, bool on) { if (g->self == on) return; g->self = on; refresh_active(g); }
static void enter_scene(Transform* t) { t->go->inScene = true; for (Transform* k : t->kids) enter_scene(k); }
void activate_new(GameObject* root) { enter_scene(root->tr); std::vector<GameObject*> ch; flags(root->tr, !root->tr->parent || root->tr->parent->go->active, ch); wake(ch, true); }
void activate_scene(std::vector<Transform*>& roots) { std::vector<GameObject*> ch; for (Transform* t : roots) enter_scene(t); for (Transform* t : roots) flags(t, true, ch); wake(ch, true, true); }

// ---- making and removing
Comp* find_comp(GameObject* g, TypeInfo* t) { for (size_t i = 0; i < g->comps.size(); i++) if (is_a(g->comps[i]->mt, t)) return g->comps[i]; return nullptr; }
GameObject* new_go(const std::string& name) { GameObject* g = new GameObject; g->name = name; adopt(g, C_GameObject, &TI_UnityEngine_GameObject); Transform* t = new Transform; adopt(t, C_Transform, &TI_UnityEngine_Transform); t->go = g; g->tr = t; g->comps.push_back(t); g->inScene = g->active = true; g_roots.push_back(t); return g; }
static int native_cls(TypeInfo* t) { static const int all[] = {C_GameObject, C_Transform, C_Camera, C_MeshRenderer, C_MeshFilter, C_Rigidbody2D, C_CircleCollider2D, C_PolygonCollider2D, C_BoxCollider2D, C_CapsuleCollider2D, C_AudioListener, C_AudioSource, C_Animator, C_TrailRenderer, C_ParticleSystem, C_ParticleSystemRenderer, C_SpriteRenderer, C_CanvasRenderer, C_Canvas, C_RectTransform, C_CanvasGroup, C_PlayableDirector, C_SpriteMask}; for (int c : all) if (class_ti(c) == t) return c; return 0; }
void to_rect(Transform* t) { if (t->rect) return; t->rect = true; t->cls = C_RectTransform; t->mt = &TI_UnityEngine_RectTransform; t->m = nullptr; t->amin = t->amax = t->pivot = {.5f, .5f}; t->size = {100, 100}; t->place(); t->apos = t->apos + V2{0, 0}; }
Comp* add_comp(GameObject* g, TypeInfo* t) { g_parts++;
  for (int i = 0; i < t->nreq; i++) if (!find_comp(g, t->req[i])) add_comp(g, t->req[i]); if (t == &TI_UnityEngine_RectTransform) { to_rect(g->tr); return g->tr; }
  Comp* c; int n = 0; if (is_a(t, &TI_UnityEngine_MonoBehaviour)) { if (!t->ctor || (t->flags & TF_ABSTRACT)) { LOG("cannot add component %s", type_full_name(t).c_str()); return nullptr; } c = new Mono; n = C_Mono; } else { n = native_cls(t); if (!n) { LOG("component %s is not part of the port", type_full_name(t).c_str()); return nullptr; } c = (Comp*)make_native(n); }
  adopt(c, n, t); c->go = g; g->comps.push_back(c); if (n == C_Canvas || n == C_CanvasRenderer) to_rect(g->tr); W(c); if (g->active && g->inScene) comp_awake(c); return c; }
static void destroy_comp(Comp* c) { if (c->dead) return; g_parts++; bool aw = c->cls == C_Mono && ((Mono*)c)->awake; comp_off(c); if (aw) { co_stop_all(c); if (auto f = script_info(c->mt)->m[M_OnDestroy]) call0(c, c->m, f); } else c->on_destroy(); forget(c); }
static void destroy_tree(Transform* t) { while (!t->kids.empty()) { Transform* k = t->kids.back(); destroy_tree(k); if (!t->kids.empty() && t->kids.back() == k) t->kids.pop_back(); } GameObject* g = t->go; for (size_t i = 0; i < g->comps.size(); i++) if (g->comps[i] != t) destroy_comp(g->comps[i]); forget(t); forget(g); }
void destroy_now(UObj* o) {
  if (!o || o->dead) return; if (o->asset && (o->cls == C_GameObject || o->cls == C_Mono)) { LOG("not destroying an asset"); return; }
  if (o->cls == C_GameObject) { GameObject* g = (GameObject*)o; Transform *t = g->tr, *p = t->parent; if (g->active) { g->self = false; refresh_active(g); if (g->dead) return; } auto& k = p ? p->kids : g_roots; auto i = std::find(k.begin(), k.end(), t); if (i != k.end()) k.erase(i); g_moves++; destroy_tree(t); if (p && !p->dead && p->go->active) send(p->go, M_ChildrenChanged); return; }
  Comp* c = dynamic_cast<Comp*>(o); if (c && c->go) { if (c == c->go->tr) return; GameObject* g = c->go; destroy_comp(c); auto i = std::find(g->comps.begin(), g->comps.end(), c); if (i != g->comps.end()) g->comps.erase(i); return; }
  if (o->cls == C_Mono) { Mono* m = (Mono*)o; if (m->m) { if (auto f = script_info(o->mt)->m[M_OnDisable]) call0(nullptr, o->m, f); if (auto f = script_info(o->mt)->m[M_OnDestroy]) call0(nullptr, o->m, f); } } forget(o); }
void destroy_later(UObj* o, float t) { if (o && !o->dead) later.push_back({t, o}); }
void run_destroys(float dt) { std::vector<int> ids; for (size_t i = 0; i < later.size();) { later[i].first -= dt; if (later[i].second->dead) { later.erase(later.begin() + i); continue; } if (later[i].first <= 0) { UObj* o = later[i].second; later.erase(later.begin() + i); destroy_now(o); i = 0; } else i++; } bury(); }
static bool pendingGone(UObj* o) { return o->dead; }

// ---- cloning
UObj* GameObject::dup() { auto* n = new GameObject(*this); n->active = n->inScene = n->keep = n->listed = false; n->sameNext = n->samePrev = nullptr; return n; } void GameObject::refs(RefFn f) { for (Comp*& c : comps) f((UObj*&)c); f((UObj*&)tr); }
UObj* Transform::dup() { auto* n = new Transform(*this); n->dirty = true; return n; } void Transform::refs(RefFn f) { Comp::refs(f); f((UObj*&)parent); for (Transform*& k : kids) f((UObj*&)k); }
UObj* Mono::dup() { auto* n = new Mono; n->go = go; n->enabled = enabled; n->aname = aname; return n; }
static std::vector<UObj*> origs; static void remap(UObj*& r) { if (r && r->twin) r = r->twin; }
static UObj* dup1(UObj* o) { L(o); UObj* n = o->dup(); if (!n) { LOG("cannot copy a %s", type_full_name(o->mt).c_str()); return nullptr; } n->m = nullptr; n->sf = nullptr; n->pid = 0; n->twin = nullptr; n->dead = n->asset = n->used = false; n->loose = o->cls == C_Material || o->cls == C_Mesh; n->loaded = true; if (Comp* c = dynamic_cast<Comp*>(n)) c->on = false; adopt(n, o->cls, o->mt); o->twin = n; origs.push_back(o); return n; }
static void dup_tree(Transform* t) { L(t); GameObject* g = L(t->go); dup1(g); for (size_t i = 0; i < g->comps.size(); i++) dup1(g->comps[i]); for (size_t i = 0; i < t->kids.size(); i++) dup_tree(t->kids[i]); }
UObj* clone(UObj* src, Transform* parent, const V3* pos, const V4* rot) {
  L(src); Comp* sc = dynamic_cast<Comp*>(src); GameObject* g = src->cls == C_GameObject ? (GameObject*)src : sc ? sc->go : nullptr; std::vector<UObj*> saved; saved.swap(origs);
  if (g) { L(g); L(g->tr); load_pending(); dup_tree(g->tr); } else dup1(src); load_pending(); std::vector<UObj*> list; list.swap(origs); for (UObj* o : list) o->twin->refs(remap); UObj* res = src->twin; GameObject* ng = g ? (GameObject*)g->twin : nullptr;
  if (ng) { Transform* t = ng->tr; t->parent = nullptr; ng->name += "(Clone)"; go_named(ng); g_moves++; if (parent) { t->parent = parent; parent->kids.push_back(t); } else g_roots.push_back(t); if (pos) { t->lp = *pos; if (rot) t->lr = *rot; } } else if (res) if (auto* s = res->nm()) *s += "(Clone)";
  for (UObj* o : list) if (o->cls == C_Mono) W(o->twin); for (UObj* o : list) if (o->cls == C_Mono && o->m) { copy_fields((uint8_t*)o->twin->m, (uint8_t*)o->m, o->mt); share_event(o->twin->m, o->mt); } for (UObj* o : list) { if (o->cls == C_Mono && o->twin->m) if (auto f = script_info(o->mt)->m[M_AfterDeserialize]) { UObj* tw = o->twin; call0(nullptr, tw->m, f); } }
  std::vector<UObj*> twins; for (UObj* o : list) { twins.push_back(o->twin); o->twin = nullptr; }
  if (ng) { V2 ap = ng->tr->apos; if (ng->tr->rect) { ng->tr->rsz = {0, 0}; ng->tr->r_piv = {-9, -9}; if (pos && !ng->tr->driven) { V3 p = ng->tr->lp; ng->tr->place(false); ng->tr->set_lp(p); } else ng->tr->place(false); } else each_go(ng->tr, [](GameObject* x) { if (x->tr->rect && x->tr->parent && !x->tr->parent->rect) x->tr->place(false); }); activate_new(ng); } else if (res && res->cls == C_Mono) so_enable((Mono*)res);
  return res; }

extern "C" {
// ---- UnityEngine.Object
static std::string name_of(UObj* o) { if (std::string* s = o->nm()) return *s; Comp* c = dynamic_cast<Comp*>(o); return c && c->go ? L(c->go)->name : ""; }
Obj* U(Object_GetName)(Obj* o) { return str_utf8(name_of(nat(o)).c_str()); } void U(Object_SetName)(Obj* o, Obj* n) { UObj* x = nat(o); Comp* c = dynamic_cast<Comp*>(x); if (c && c->go) { g_names++; c->go->name = str_to_utf8(n); go_named(c->go); } else if (std::string* s = x->nm()) { g_names++; *s = str_to_utf8(n); if (x->cls == C_GameObject) go_named((GameObject*)x); } }
Obj* U(Object_ToString_Object)(Obj* o) { UObj* x = raw(o); if (!x) return str_utf8("null"); L(x); return str_utf8((name_of(x) + " (" + type_full_name(x->mt) + ")").c_str()); }
int32_t U(Object_GetOffsetOfInstanceIDInCPlusPlusObject)() { UObj* o = g_objs.empty() ? nullptr : (UObj*)16; return o ? (int32_t)((intptr_t)&o->id - 16) : (int32_t)sizeof(void*); }
int32_t U(Object_get_hideFlags)(Obj* o) { return nat(o)->hide; } void U(Object_set_hideFlags)(Obj* o, int32_t h) { nat(o)->hide = (uint8_t)h; }
void U(Object_Destroy_Object_Single)(Obj* o, float t) { destroy_later(raw(o), t); } void U(Object_DestroyImmediate_Object_Boolean)(Obj* o, uint8_t) { destroy_now(raw(o)); }
static GameObject* go_of(UObj* o) { if (o->cls == C_GameObject) return (GameObject*)o; Comp* c = dynamic_cast<Comp*>(o); return c ? c->go : nullptr; }
void U(Object_DontDestroyOnLoad)(Obj* o) { GameObject* g = go_of(nat(o)); if (!g) return; Transform* t = g->tr; while (t->parent) t = t->parent; t->go->keep = true; }
Obj* U(Object_FindObjectFromInstanceID)(int32_t id) { return W(by_id(id)); }
static Obj* to_arr(TypeInfo* t, std::vector<UObj*>& v) { Obj* a = new_arr_(arr_type(t), v.size()); for (size_t i = 0; i < v.size(); i++) arr_data<Obj*>(a)[i] = W(v[i]); return a; }
static bool alive(UObj* o, bool inactive) { if (o->dead || o->asset) return false; GameObject* g = go_of(o); return !g || g->inScene && (inactive || g->active); }
// all objects of a class and of what is derived from it, the oldest first: the game relies on finding what has survived a change of the scene before its new double
static const std::vector<UObj*>& all_of(TypeInfo* k) {
  static std::vector<UObj*> v; v.clear(); if (!is_a(k, &TI_UnityEngine_MonoBehaviour)) { for (UObj* o : g_objs) if (o && is_a(o->mt, k)) v.push_back(o); std::sort(v.begin(), v.end(), [](UObj* a, UObj* b) { return a->born < b->born; }); return v; }
  struct Kin { size_t classes = 0; std::vector<std::vector<Mono*>*> lists; }; static std::unordered_map<TypeInfo*, Kin> kin; Kin& e = kin[k]; if (e.classes != byClass.size()) { e.classes = byClass.size(); e.lists.clear(); for (auto& c : byClass) if (is_a(c.first, k)) e.lists.push_back(&c.second); }
  int used = 0; for (auto* l : e.lists) if (!l->empty()) { v.insert(v.end(), l->begin(), l->end()); used++; } if (used > 1) std::sort(v.begin(), v.end(), [](UObj* a, UObj* b) { return a->born < b->born; }); return v; }
Obj* U(Object_FindObjectsOfType_Type_Boolean)(Obj* t, uint8_t inactive) { TypeInfo* k = type_info(NN(t)); std::vector<UObj*> v; for (UObj* o : all_of(k)) if (alive(o, inactive) && (o->cls == C_GameObject || dynamic_cast<Comp*>(o) && ((Comp*)o)->go)) { if (o->cls != C_GameObject && !inactive && !((Comp*)o)->go->active) continue; v.push_back(o); } return to_arr(k, v); }
Obj* U(ResourcesAPIInternal_FindObjectsOfTypeAll)(Obj* t) { TypeInfo* k = type_info(NN(t)); std::vector<UObj*> v; for (UObj* o : all_of(k)) if (!o->dead) v.push_back(o); return to_arr(k, v); }
Obj* U(Object_Internal_CloneSingle)(Obj* o) { return W(clone(nat(o), nullptr, nullptr, nullptr)); } Obj* U(Object_Internal_InstantiateSingle_Injected)(Obj* o, intptr_t p, intptr_t r) { return W(clone(nat(o), nullptr, (V3*)p, (V4*)r)); }
// ---- Component, Behaviour
Obj* U(Component_get_gameObject)(Obj* c) { return W(N<Comp>(c)->go); } Obj* U(Component_get_transform)(Obj* c) { return W(L(N<Comp>(c)->go)->tr); }
void U(Component_GetComponentFastPath)(Obj* c, Obj* t, intptr_t out) { ((Obj**)out)[-1] = W(find_comp(L(N<Comp>(c)->go), type_info(t))); }
static void to_list(Obj* list, std::vector<UObj*>& v) { ListObj* l = (ListObj*)NN(list); if (!l->items || ((Arr*)l->items)->len < v.size()) { TypeInfo* at = l->items ? l->items->klass : nullptr; l->items = new_arr_(at, std::max<size_t>(v.size(), 4)); } Obj** d = arr_data<Obj*>(l->items); int old = l->size; for (size_t i = 0; i < v.size(); i++) d[i] = W(v[i]); for (int i = (int)v.size(); i < old; i++) d[i] = nullptr; l->size = (int)v.size(); l->version++; }
static void own(GameObject* g, TypeInfo* k, std::vector<UObj*>& v) { L(g); for (Comp* c : g->comps) if (is_a(c->mt, k)) v.push_back(L(c)); }
void U(Component_GetComponentsForListInternal)(Obj* c, Obj* t, Obj* list) { std::vector<UObj*> v; own(N<Comp>(c)->go, type_info(t), v); to_list(list, v); }
uint8_t U(Behaviour_get_enabled)(Obj* c) { return N<Comp>(c)->enabled; } void U(Behaviour_set_enabled)(Obj* c, uint8_t e) { comp_enabled(N<Comp>(c), e); } uint8_t U(Behaviour_get_isActiveAndEnabled)(Obj* c) { Comp* x = N<Comp>(c); return x->enabled && x->go && x->go->active; }
// ---- GameObject
void U(GameObject_Internal_CreateGameObject)(Obj* self, Obj* n) { GameObject* g = new_go(n ? str_to_utf8(n) : "New Game Object"); g->m = self; ((O_UnityEngine_Object*)self)->f_m_CachedPtr = (intptr_t)(UObj*)g; }
Obj* U(GameObject_get_transform)(Obj* g) { return W(N<GameObject>(g)->tr); } uint8_t U(GameObject_get_activeSelf)(Obj* g) { return N<GameObject>(g)->self; } uint8_t U(GameObject_get_activeInHierarchy)(Obj* g) { return N<GameObject>(g)->active; } void U(GameObject_SetActive)(Obj* g, uint8_t a) { set_active(N<GameObject>(g), a); }
int32_t U(GameObject_get_layer)(Obj* g) { return N<GameObject>(g)->layer; } void U(GameObject_set_layer)(Obj* g, int32_t l) { N<GameObject>(g)->layer = l; } Obj* U(GameObject_get_tag)(Obj* g) { return str_utf8(tag_name(N<GameObject>(g)->tag).c_str()); }
void U(GameObject_GetComponentFastPath)(Obj* g, Obj* t, intptr_t out) { ((Obj**)out)[-1] = W(find_comp(N<GameObject>(g), type_info(t))); } void U(GameObject_TryGetComponentFastPath)(Obj* g, Obj* t, intptr_t out) { ((Obj**)out)[-1] = W(find_comp(N<GameObject>(g), type_info(t))); } Obj* U(GameObject_GetComponent_Type)(Obj* g, Obj* t) { return W(find_comp(N<GameObject>(g), type_info(t))); }
static Comp* in_kids(GameObject* g, TypeInfo* k, bool off) { L(g); if (off || g->active || g->asset) if (Comp* c = find_comp(g, k)) return c; L(g->tr); for (size_t i = 0; i < g->tr->kids.size(); i++) if (Comp* c = in_kids(L(g->tr->kids[i])->go, k, off)) return c; return nullptr; }
Obj* U(GameObject_GetComponentInChildren_Type_Boolean)(Obj* g, Obj* t, uint8_t off) { return W(in_kids(N<GameObject>(g), type_info(t), off)); }
Obj* U(GameObject_GetComponentInParent_Type_Boolean)(Obj* g, Obj* t, uint8_t off) { TypeInfo* k = type_info(t); for (Transform* x = N<GameObject>(g)->tr; x; x = L(L(x)->parent)) if (off || L(x->go)->active || x->go->asset) if (Comp* c = find_comp(x->go, k)) return W(c); return nullptr; }
static void down(GameObject* g, TypeInfo* k, bool off, std::vector<UObj*>& v) { L(g); if (off || g->active || g->asset) own(g, k, v); L(g->tr); for (size_t i = 0; i < g->tr->kids.size(); i++) down(L(g->tr->kids[i])->go, k, off, v); }
Obj* U(GameObject_GetComponentsInternal)(Obj* g, Obj* t, uint8_t typed, uint8_t rec, uint8_t off, uint8_t rev, Obj* list) { GameObject* x = N<GameObject>(g); TypeInfo* k = type_info(t); std::vector<UObj*> v; if (!rec) own(x, k, v); else if (rev) { for (Transform* p = x->tr; p; p = L(p->parent)) if (off || L(p->go)->active || p->go->asset) own(p->go, k, v); } else down(x, k, off, v); if (list) { to_list(list, v); return nullptr; } return to_arr(typed ? k : &TI_UnityEngine_Component, v); }
Obj* U(GameObject_Internal_AddComponentWithType)(Obj* g, Obj* t) { return W(add_comp(N<GameObject>(g), type_info(NN(t)))); }
static bool before(Transform* a, Transform* b) { // in the tree of the scene, read from top to bottom
  std::vector<int> p[2]; for (int i = 0; i < 2; i++) { for (Transform* x = i ? b : a; x; x = x->parent) { auto& k = x->parent ? x->parent->kids : g_roots; p[i].push_back((int)(std::find(k.begin(), k.end(), x) - k.begin())); } std::reverse(p[i].begin(), p[i].end()); } return p[0] < p[1]; }
Transform* find_child_path(Transform* t, const std::string& p);
GameObject* find_go(const std::string& name) { // the first active thing with this name, or this path; "/name" is at the top of the scene
  size_t b = !name.empty() && name[0] == '/', e = name.find('/', b), n = (e == std::string::npos ? name.size() : e) - b; uint32_t key = name_key(name.data() + b, n); std::vector<Transform*> v;
  for (GameObject* g = byName[key & 4095]; g; g = g->sameNext) { if (g->nameKey != key || !g->active || g->name.size() != n || memcmp(g->name.data(), name.data() + b, n)) continue; Transform* t = g->tr; if (!t || (b && t->parent)) continue; while (t && t->parent) { t = t->parent; if (!t->go->active) t = nullptr; } if (t && std::find(g_roots.begin(), g_roots.end(), t) != g_roots.end()) v.push_back(g->tr); }
  if (v.size() > 1) std::sort(v.begin(), v.end(), before); for (Transform* t : v) { Transform* r = e == std::string::npos ? t : find_child_path(t, name.substr(e + 1)); if (r && r->go->active) return r->go; } return nullptr; }
Obj* U(GameObject_Find)(Obj* n) { return W(find_go(str_to_utf8(NN(n)))); }
static void tagged(Transform* t, int id, std::vector<UObj*>& v) { if (!t->go->active) return; if (t->go->tag == id) v.push_back(t->go); for (Transform* k : t->kids) tagged(k, id, v); }
Obj* U(GameObject_FindGameObjectsWithTag)(Obj* s) { std::vector<UObj*> v; int id = tag_id(str_to_utf8(NN(s))); for (Transform* t : g_roots) tagged(t, id, v); return to_arr(&TI_UnityEngine_GameObject, v); } Obj* U(GameObject_FindGameObjectWithTag)(Obj* s) { std::vector<UObj*> v; int id = tag_id(str_to_utf8(NN(s))); for (Transform* t : g_roots) { tagged(t, id, v); if (!v.empty()) return W(v[0]); } return nullptr; }
void U(GameObject_SendMessage_String_Object_SendMessageOptions)(Obj* g, Obj* n, Obj* arg, int32_t) { GameObject* x = N<GameObject>(g); std::string s = str_to_utf8(n); for (size_t i = 0; i < x->comps.size(); i++) { Comp* c = x->comps[i]; if (c->cls == C_Mono && c->m) if (const MethodMeta* m = find_method(c->mt, s.c_str())) call1(c, c->m, m, arg); } }
// ---- ScriptableObject
void U(ScriptableObject_CreateScriptableObject)(Obj* self) { if (raw(self)) return; Mono* m = new Mono; m->m = self; adopt(m, C_Mono, self->klass); ((O_UnityEngine_Object*)self)->f_m_CachedPtr = (intptr_t)(UObj*)m; }
Obj* U(ScriptableObject_CreateScriptableObjectInstanceFromType)(Obj* t, uint8_t) { Mono* m = new Mono; adopt(m, C_Mono, type_info(NN(t))); Obj* o = W(m); so_enable(m); return o; }
uint8_t U(MonoBehaviour_IsObjectMonoBehaviour)(Obj* o) { UObj* x = nat(o); return x->cls == C_Mono && ((Mono*)x)->go; }
// ---- lists used by the C# side without allocation
Obj* U(NoAllocHelpers_ExtractArrayFromList)(Obj* l) { return ((ListObj*)NN(l))->items; }
void U(NoAllocHelpers_Internal_ResizeList)(Obj* o, int32_t n) { ListObj* l = (ListObj*)NN(o); if (((Arr*)l->items)->len < (uint32_t)n) { Obj* a = new_arr_(l->items->klass, n); memcpy(((Arr*)a)->data, ((Arr*)l->items)->data, (size_t)l->size * a->klass->size); l->items = a; } l->size = n; l->version++; }
}
