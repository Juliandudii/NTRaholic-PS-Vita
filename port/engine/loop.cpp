// The frame loop: scenes, script callbacks, coroutines, delayed calls, time; and UnityEvent listeners.
#include "engine.h"
#include "tailor.h"
#include "disk.h"
extern "C" void text_ready(); // text.cpp
#include "gfx.h"
struct Texture; extern Texture* g_pointer; // render.cpp: the picture of the mouse pointer the game asks for
TimeState T_; int g_frame = 1; bool g_quit; float g_scale_max = 1.f / 3;
struct Coroutine { Obj *e = nullptr, *h = nullptr; Mono* owner = nullptr; uint8_t wait = 0; bool dead = false; double until = 0; int frame = 0; Coroutine* next = nullptr; };
enum { W_NONE, W_FRAME, W_TIME, W_FIXED, W_END, W_CO };
struct Inv { Mono* m; const MethodMeta* f; double at; float rep; int frame; };
static std::vector<Coroutine*> cors, corsAdd; static std::vector<Inv> invs; static std::vector<Obj*> extraRoots; static std::unordered_map<const MethodMeta*, Obj*> fakes;

// ---- lists of scripts that want a call every frame
struct List { std::vector<Mono*> v, add; bool dirty = false; }; static List lists[3]; static const Msg kinds[3] = {M_Update, M_LateUpdate, M_FixedUpdate}; static std::vector<Mono*> starts;
static int ord(Mono* m) { return script_info(m->mt)->order; }
static void merge(List& l) { if (l.dirty) { l.v.erase(std::remove(l.v.begin(), l.v.end(), nullptr), l.v.end()); l.dirty = false; } if (l.add.empty()) return; for (Mono* m : l.add) if (m) l.v.push_back(m); l.add.clear(); std::stable_sort(l.v.begin(), l.v.end(), [](Mono* a, Mono* b) { return ord(a) < ord(b); }); }
void script_listen(Mono* m, bool on) {
  if (m->mt == &TI_Live2D_Cubism_Rendering_CubismRenderController) l2d_listen(m, on);
  ScriptInfo* s = script_info(m->mt); for (int i = 0; i < 3; i++) { if (!s->m[kinds[i]]) continue; List& l = lists[i]; if (on) { if (!(m->listed & 1 << i)) { l.add.push_back(m); m->listed |= 1 << i; } } else if (m->listed & 1 << i) { m->listed &= ~(1 << i); auto it = std::find(l.v.begin(), l.v.end(), m); if (it != l.v.end()) { *it = nullptr; l.dirty = true; } else for (Mono*& q : l.add) if (q == m) q = nullptr; } }
  if (!m->started && s->m[M_Start]) { if (on) starts.push_back(m); else for (Mono*& q : starts) if (q == m) q = nullptr; } }
static void start(Mono* m) { if (m->started) return; m->started = true; if (auto f = script_info(m->mt)->m[M_Start]) call0(m, m->m, f); }
static void run_starts() { for (int n = 0; n < 50 && !starts.empty(); n++) { std::vector<Mono*> v; v.swap(starts); for (size_t i = 0; i < v.size(); i++) { Mono* m = v[i]; if (!m || !g_objs[m->id / 2 - 1] || m->dead) continue; if (!m->on) continue; start(m); } } }
Mono* g_now; float g_dtOnce = -1; // the script whose Update runs; a different length of the frame for its next question about it
static void run(int k) { List& l = lists[k]; merge(l); for (size_t i = 0; i < l.v.size(); i++) { Mono* m = l.v[i]; if (!m) continue; if (!m->started) { start(m); if (l.v[i] != m) continue; } g_now = m; call0(m, m->m, script_info(m->mt)->m[kinds[k]]); g_dtOnce = -1; } g_now = nullptr; }
void scripts_on(TypeInfo* const* t, Mono** out, int n) { for (int i = 0; i < n; i++) out[i] = nullptr; for (auto* v : {&lists[0].v, &lists[0].add}) for (Mono* m : *v) if (m) for (int i = 0; i < n; i++) if (m->mt == t[i]) out[i] = m; } // which of these scripts are active

// ---- coroutines
static void co_run(Coroutine* c);
static Coroutine* co_new(Mono* m, Obj* e) { Coroutine* c = new Coroutine; c->owner = m; c->e = e; cors.push_back(c); c->h = gc_new(&TI_UnityEngine_Coroutine); ((O_UnityEngine_Coroutine*)c->h)->f_m_Ptr = (intptr_t)c; return c; }
static void co_end(Coroutine* c, bool cont) { if (c->dead) return; c->dead = true; if (c->h) ((O_UnityEngine_Coroutine*)c->h)->f_m_Ptr = 0; Coroutine* n = c->next; c->next = nullptr; if (cont && n && !n->dead) co_run(n); }
static void co_run(Coroutine* c) {
  for (;;) { bool more = false; c->wait = W_NONE; Obj* cur = nullptr; char b[220]; bool failed = false;
    try { auto f = itf_(c->e, &TI_System_Collections_IEnumerator); more = ((uint8_t(*)(Obj*))f[0])(c->e); if (more && !c->dead) cur = ((Obj * (*)(Obj*)) f[1])(c->e); }
    catch (ManagedEx& x) { failed = true; static std::unordered_map<std::string, int> seen; std::string t = type_full_name(c->e->klass) + ": " + ex_text(x.obj); if (++seen[t] <= 3) { LOG("[exception] %s", t.c_str()); print_trace_for(x.obj); } }
    if (c->dead) return; if (failed) { co_end(c, false); return; } if (!more) { co_end(c, true); return; }
    c->frame = g_frame; c->wait = W_FRAME; if (!cur) return; TypeInfo* k = cur->klass;
    if (k == &TI_UnityEngine_WaitForSeconds) { c->wait = W_TIME; c->until = T_.time + wait_of(c->owner, ((O_UnityEngine_WaitForSeconds*)cur)->f_m_Seconds); return; } if (k == &TI_UnityEngine_WaitForEndOfFrame) { c->wait = W_END; return; } if (k == &TI_UnityEngine_WaitForFixedUpdate) { c->wait = W_FIXED; return; }
    if (k == &TI_UnityEngine_Coroutine) { Coroutine* o = (Coroutine*)((O_UnityEngine_Coroutine*)cur)->f_m_Ptr; if (!o || o->dead) continue; o->next = c; c->wait = W_CO; return; }
    if (isinst_(cur, &TI_System_Collections_IEnumerator)) { Coroutine* n = co_new(c->owner, cur); n->next = c; c->wait = W_CO; co_run(n); return; } return; } }
Obj* co_begin(Mono* m, Obj* e) { if (!m->go || !m->go->active) { LOG("Coroutine couldn't be started because the game object '%s' is inactive", m->go ? m->go->name.c_str() : "?"); return nullptr; } Coroutine* c = co_new(m, e); Obj* h = c->h; co_run(c); return h; }
void co_start(Mono* m, Obj* e) { co_begin(m, e); }
void co_hurry(Mono* m) { for (Coroutine* c : cors) if (!c->dead && c->owner == m && c->wait == W_TIME && c->until > T_.time) c->until = T_.time; }
void co_stop_all(Comp* m) { for (Coroutine* c : cors) if (c->owner == m) co_end(c, false); }
void coroutines_run(int phase) { size_t n = cors.size(); for (size_t i = 0; i < n && i < cors.size(); i++) { Coroutine* c = cors[i]; if (c->dead) continue; if (phase == W_FRAME) { if (c->frame >= g_frame) continue; if (c->wait == W_FRAME || c->wait == W_TIME && T_.time >= c->until) co_run(c); } else if (c->wait == phase) co_run(c); }
  static int calls; if (phase == W_FRAME) { size_t k = 0; for (Coroutine* c : cors) if (c->dead) { for (Coroutine* o : cors) if (o->next == c) o->next = nullptr; } for (Coroutine* c : cors) { if (c->dead) delete c; else cors[k++] = c; } cors.resize(k); } }
static void mark_loop() { for (Coroutine* c : cors) { if (c->dead) continue; if (c->e) gc_mark(c->e); if (c->h) gc_mark(c->h); } for (Obj* o : extraRoots) gc_mark(o); for (auto& f : fakes) gc_mark(f.second); }
// ---- MonoBehaviour.Invoke
void invoke_run() { size_t n = invs.size(); for (size_t i = 0; i < n && i < invs.size(); i++) { Inv v = invs[i]; if (!v.m || v.m->dead) { invs[i].m = nullptr; continue; } if (v.frame >= g_frame || T_.time < v.at) continue; if (v.rep > 0) { invs[i].at += v.rep; if (invs[i].at < T_.time) invs[i].at = T_.time; invs[i].frame = g_frame; } else invs[i].m = nullptr; call0(v.m, v.m->m, v.f); }
  invs.erase(std::remove_if(invs.begin(), invs.end(), [](Inv& v) { return !v.m; }), invs.end()); }
void invoke_forget(UObj* o) { for (Inv& v : invs) if (v.m == o) v.m = nullptr; }
void loop_scrub() { for (Mono*& m : starts) if (m && m->dead) m = nullptr; for (List& l : lists) { for (Mono*& m : l.v) if (m && m->dead) { m = nullptr; l.dirty = true; } for (Mono*& m : l.add) if (m && m->dead) m = nullptr; } for (Coroutine* c : cors) if (c->owner && c->owner->dead) { co_end(c, false); c->owner = nullptr; } }

// ---- scenes
void bury(bool all); static int curScene = -1, nextScene = -1, sceneSerial = 0; static std::string curName;
const std::string& scene_name() { return curName; } int scene_pending() { return nextScene; }
static int scene_index(const std::string& s) { auto& v = build_scenes(); for (size_t i = 0; i < v.size(); i++) if (v[i] == s) return (int)i; for (size_t i = 0; i < v.size(); i++) if (!strcasecmp(v[i].c_str(), s.c_str())) return (int)i; return -1; }
void scene_request(int i) { if (i < 0 || i >= (int)build_scenes().size()) { LOG("no scene %d", i); return; } nextScene = i; }
int free_unused(); std::vector<uint8_t> parts_mask(SFile* f);
void app_scene(const std::string& scene); void render_wait(float done); void render_wait_end(); extern bool g_booting;
// what the scene can show is read now and not at the moment when it turns up: descriptions of pictures, animations, heads of sounds (the pictures themselves come ahead in the background, see tex.cpp)
static int load_rest() { int k = 0; for (bool more = true; more;) { more = false; for (size_t i = 0; i < g_objs.size(); i++) { UObj* o = g_objs[i]; if (!o || o->dead || o->loaded) continue; int c = o->cls; if (c == C_Sprite || c == C_Texture2D || c == C_Material || c == C_AnimatorController || c == C_AnimationClip || c == C_AudioClip || c == C_Font) { load_now(o); k++; more = true; } } } load_pending(); return k; }
// figures whose shape is a text of 100 to 260 KB (two on the street, four in the hot spring): the original reads it in the picture in which they appear, that would take up to 140 ms
static void spine_ready() { for (Mono* m : monos_of(&TI_Spine_Unity_SkeletonAnimation)) if (m->m) if (Obj* d = ((O_Spine_Unity_SkeletonRenderer*)m->m)->f_skeletonDataAsset) guard("figure", [&] { Spine_Unity_SkeletonDataAsset_GetSkeletonData(d, 1); }); }
// the bubbles, photos and answers of the chats: the original reads them all in the picture in which the first chat opens
static void chat_ready() { if (monos_of(&TI_conversation_script).empty()) return; std::vector<UObj*> v; res_all("msg", class_ti(C_GameObject), v); }
void l2d_scene(bool begins); bool l2d_ahead(); void anim_scene(bool begins); void anim_ahead(); bool tex_ahead_busy(); extern int g_uiCorners; bool page_any(); void tex_idle(); void stand_drop(); static void scene_switch() {
  float w0 = g_booting ? .6f : 0, w1 = 1 - w0; auto wait = [&](float d) { render_wait(w0 + w1 * d); }; wait(0); int n = nextScene; nextScene = -1; std::string file = "level" + std::to_string(n); double t0 = real_now();
  l2d_scene(false); anim_scene(false); std::vector<Transform*> old = g_roots; for (Transform* t : old) if (!t->dead && !t->go->keep) set_active(t->go, false); for (Transform* t : old) if (!t->dead && !t->go->keep) destroy_now(t->go); run_destroys(0); bury(true); size_t oldN = g_objs.size();
  curScene = n; curName = build_scenes()[n]; sceneSerial++; tex_place("scene " + std::to_string(n)); stand_drop(); const int gone = free_unused(); tex_idle(); double t1 = real_now();
  SFile* f = sfile(file); if (!f) return; std::vector<Transform*> roots; std::vector<UObj*> all; all.reserve(f->recs.size()); std::vector<uint8_t> skip = parts_mask(f); for (size_t i = 0; i < f->recs.size(); i++) if (!skip[i]) if (UObj* o = f->at((int)i)) { o->asset = false; all.push_back(o); }
  wait(.15f); size_t k = 0; for (UObj* o : all) { if (!(++k & 63)) wait(.15f + .6f * k / all.size()); if (!o->loaded) load_now(o); } load_pending(); for (UObj* o : all) if (o->cls == C_Transform || o->cls == C_RectTransform) { Transform* t = (Transform*)o; if (!t->parent) { roots.push_back(t); g_roots.push_back(t); } }
  double t2 = real_now(); wait(.8f); for (Transform* t : roots) each_go(t, [](GameObject* g) { if (g->tr->rect && (!g->tr->parent || !g->tr->parent->rect)) g->tr->place(false); }); for (UObj* o : all) { int k = f->find(o->pid); f->inst[k] = nullptr; o->sf = nullptr; if (o->cls == C_Material || o->cls == C_Mesh || o->cls == C_Mono && !((Mono*)o)->go) o->loose = true; } // objects of a scene are not found through the file again
  if (sceneSerial == 1) run_init(1); for (UObj* o : all) if (o->mt == &TI_I2_Loc_LanguageSource) tailor_texts((Mono*)o); canvases_layout(); activate_scene(roots); tailor_scene(curName); app_scene(curName); wait(1); V_UnityEngine_SceneManagement_Scene s{sceneSerial}; guard("sceneLoaded", [&] { UnityEngine_SceneManagement_SceneManager_Internal_SceneLoaded(s, 0); }); if (sceneSerial == 1) run_init(0); double t3 = real_now(); chat_ready(); int rest = load_rest(); spine_ready();
  l2d_scene(true); anim_scene(true); text_ready(); shaders_ready(); gc_collect(true); render_wait_end(); extern size_t g_diskBytes, g_cardReads; static size_t was, wasCard; LOG("scene %s: %d objects; unload %.2f s (%d unused parts removed), read %.2f s, start %.2f s, rest %.2f s for %d; %.1f MB of objects unpacked since the last one, %d pieces straight from the card", curName.c_str(), (int)all.size(), t1 - t0, gone, t2 - t1, t3 - t2, real_now() - t3, rest, (g_diskBytes - was) / 1048576.0, (int)(g_cardReads - (g_cardReads < wasCard ? 0 : wasCard))); was = g_diskBytes; wasCard = g_cardReads; }
void run_init(int when) { for (int i = 0; i < n_init_methods; i++) if (init_methods[i].when == when) guard("startup method", [&] { init_methods[i].fn(); }); }

// ---- one frame
void loop_init() { objects_init(); gc_on_mark(mark_loop); run_init(4); run_init(2); run_init(3); T_.real = real_now(); }
extern "C" void live2d_after_update();
void loop_frame(float real) {
  if (nextScene >= 0) { double a = real_now(); scene_switch(); real = 1.f / 60; g_woken = 0; }
  g_frame++; T_.udt = real; T_.unscaled += real; float d = std::min(real, g_scale_max) * T_.scale; T_.dt = d; T_.time += d; T_.smooth = T_.smooth * .8f + d * .2f; input_frame();
  run_starts(); while (T_.fixed + T_.fdt <= T_.time) { T_.fixed += T_.fdt; T_.inFixed = true; run(2); run_destroys(0); physics_step(T_.fdt); coroutines_run(W_FIXED); T_.inFixed = false; }
  input_mouse_events(); run(0); run_destroys(d); run_starts(); coroutines_run(W_FRAME); invoke_run(); anim_update(d); run(1); guard("live2d", [] { Live2D_Cubism_Core_CubismModel_OnModelsUpdate(); }); run_destroys(0); tailor_frame(real);
  canvases_layout(); guard("canvas", [] { UnityEngine_Canvas_SendWillRenderCanvases(); }); audio_update(); render_frame(); coroutines_run(W_END); if (gc_wanted(g_black > 1)) gc_collect(true); else { gc_ahead(); const bool full = (g_uiCorners > 4000 && page_any()) || g_woken > 24; /* a large page is work enough for one picture, and nothing new can appear behind it; the same goes for a picture in which many things woke up */ g_uiCorners = 0; if (!full && !tex_ahead_busy() && !l2d_ahead()) anim_ahead(); } g_woken = 0; /* what a finger switches on before the next picture counts for that one */ }

// ---- UnityEvent listeners: a small object stands in for MethodInfo and carries the translated method
struct FakeMethod : Obj { const MethodMeta* m; }; static TypeInfo* fakeType() { static TypeInfo t; static TypeInfo* sup[1] = {&TI_System_Object}; if (!t.name) { t = TI_System_Object; t.asmn = "mscorlib"; t.ns = "System.Reflection"; t.name = "MethodInfo"; t.base = &TI_System_Object; t.supers = sup; t.depth = 1; t.size = sizeof(FakeMethod); t.nrefs = 0; t.refs = nullptr; t.typeObj = nullptr; t.user = nullptr; t.arrOf = nullptr; } return &t; }
static Obj* fake(const MethodMeta* m) { if (!m || !m->fn) return nullptr; Obj*& o = fakes[m]; if (!o) { o = gc_new(fakeType()); ((FakeMethod*)o)->m = m; } return o; }
static const MethodMeta* pick(TypeInfo* k, const char* name, int np, TypeInfo* p0) { for (; k; k = k->base) for (int i = 0; i < k->nmethods; i++) { const MethodMeta& m = k->methods[i]; if (m.np != np || strcmp(m.name, name)) continue; if (np == 1 && p0 && m.p0 && m.p0 != p0 && !((p0->flags & TF_ENUM || m.p0->flags & TF_ENUM) && m.p0->size == p0->size) && !(!(m.p0->flags & TF_VT) && !(p0->flags & TF_VT) && is_a(p0, m.p0))) continue; if (m.fn) return &m; } return nullptr; }
extern "C" {
Obj* U(Events_UnityEventBase_FindMethod_PersistentCall)(Obj* ev, Obj* call) {
  auto* c = (O_UnityEngine_Events_PersistentCall*)call; UObj* o = raw(c->f_m_Target); if (!o || !c->f_m_MethodName) return nullptr; std::string n = str_to_utf8(c->f_m_MethodName); const MethodMeta* m = nullptr; auto* a = (O_UnityEngine_Events_ArgumentCache*)c->f_m_Arguments;
  switch (c->f_m_Mode) { case 0: { TypeInfo* e = ev->klass; while (e && !(e->ngargs && !strncmp(e->name, "UnityEvent`", 11))) e = e->base; m = e ? pick(o->mt, n.c_str(), e->ngargs, e->ngargs == 1 ? e->gargs[0] : nullptr) : pick(o->mt, n.c_str(), 0, nullptr); break; }
    case 1: m = pick(o->mt, n.c_str(), 0, nullptr); break; case 2: { UObj* x = raw(a->f_m_ObjectArgument); m = pick(o->mt, n.c_str(), 1, x ? x->mt : &TI_UnityEngine_Object); break; } case 3: m = pick(o->mt, n.c_str(), 1, &TI_System_Int32); break; case 4: m = pick(o->mt, n.c_str(), 1, &TI_System_Single); break; case 5: m = pick(o->mt, n.c_str(), 1, &TI_System_String); break; case 6: m = pick(o->mt, n.c_str(), 1, &TI_System_Boolean); break; }
  if (!m) LOG("UnityEvent: no method %s.%s (mode %d)", type_full_name(o->mt).c_str(), n.c_str(), c->f_m_Mode); return fake(m); }
Obj* U(Events_PersistentCall_GetObjectCall)(Obj*, Obj*, Obj*) { LOG("UnityEvent listener with an object argument is not supported"); return nullptr; }
Obj* System_Delegate_CreateDelegate_Type_Object_MethodInfo(Obj* t, Obj* target, Obj* m) { if (!m || m->klass != fakeType()) throw_ex(&TI_System_NotSupportedException, "CreateDelegate"); return new_delegate(type_info(NN(t)), target, ((FakeMethod*)m)->m->fn); }
Obj* System_Delegate_CreateDelegate_Type_MethodInfo(Obj* t, Obj* m) { return System_Delegate_CreateDelegate_Type_Object_MethodInfo(t, nullptr, m); }
uint8_t System_Reflection_MethodBase_get_IsStatic(Obj* m) { return m && m->klass == fakeType() && ((FakeMethod*)m)->m->flags & 1; } uint8_t System_Reflection_MethodInfo_op_Equality(Obj* a, Obj* b) { return a == b; } uint8_t System_Reflection_MethodInfo_op_Inequality(Obj* a, Obj* b) { return a != b; }

// ---- MonoBehaviour
Obj* U(MonoBehaviour_StartCoroutineManaged2)(Obj* self, Obj* e) { return co_begin(N<Mono>(self), NN(e)); }
void U(MonoBehaviour_StopAllCoroutines)(Obj* self) { co_stop_all(N<Mono>(self)); } void U(MonoBehaviour_StopCoroutineManaged)(Obj* self, Obj* h) { if (!h) return; Coroutine* c = (Coroutine*)((O_UnityEngine_Coroutine*)h)->f_m_Ptr; if (c) co_end(c, false); }
void U(MonoBehaviour_StopCoroutineFromEnumeratorManaged)(Obj* self, Obj* e) { for (Coroutine* c : cors) if (c->e == e && !c->dead) { co_end(c, false); return; } }
void U(MonoBehaviour_InvokeDelayed)(Obj* self, Obj* n, float t, float rep) { Mono* m = N<Mono>(self); std::string s = str_to_utf8(NN(n)); const MethodMeta* f = pick(m->mt, s.c_str(), 0, nullptr); if (!f) { LOG("Invoke: no method %s.%s", type_full_name(m->mt).c_str(), s.c_str()); return; } invs.push_back({m, f, T_.time + t, rep, g_frame}); }
void U(MonoBehaviour_Internal_CancelInvokeAll)(Obj* self) { invoke_forget(raw(self)); }
// ---- time
float U(Time_get_deltaTime)() { if (g_dtOnce >= 0) { float d = g_dtOnce; g_dtOnce = -1; return d; } return T_.inFixed ? T_.fdt : T_.dt; } float U(Time_get_fixedDeltaTime)() { return T_.fdt; } int32_t U(Time_get_frameCount)() { return g_frame; } 
#ifdef __vita__
float U(Time_get_realtimeSinceStartup)() { return (float)(real_now() - T_.real); }
#else // tests that compare every picture (HASHES) must not depend on how fast the computer is
float U(Time_get_realtimeSinceStartup)() { static const bool even = getenv("HASHES") || getenv("EVEN"); return even ? g_frame / 60.f : (float)(real_now() - T_.real); }
#endif
 float U(Time_get_smoothDeltaTime)() { return T_.smooth; }
float U(Time_get_time)() { return (float)(T_.inFixed ? T_.fixed : T_.time); } float U(Time_get_timeScale)() { return T_.scale; } float U(Time_get_unscaledDeltaTime)() { return T_.udt; } float U(Time_get_unscaledTime)() { return (float)T_.unscaled; }
// ---- scenes
Obj* U(SceneManagement_SceneManagerAPIInternal_LoadSceneAsyncNameIndexInternal_Injected)(Obj* name, int32_t idx, intptr_t, uint8_t) { int i = idx; if (name && LEN(name)) i = scene_index(str_to_utf8(name)); scene_request(i); return gc_new(&TI_UnityEngine_AsyncOperation); }
void U(SceneManagement_SceneManager_GetActiveScene_Injected)(intptr_t o) { *(int32_t*)o = sceneSerial; } void U(SceneManagement_SceneManager_GetSceneAt_Injected)(int32_t, intptr_t o) { *(int32_t*)o = sceneSerial; } int32_t U(SceneManagement_SceneManager_get_sceneCount)() { return 1; } Obj* U(SceneManagement_Scene_GetNameInternal)(int32_t) { return str_utf8(curName.c_str()); }
// ---- application, screen, system
void U(Application_OpenURL)(Obj*) {} void U(Application_Quit_Int32)(int32_t) { g_quit = true; } uint8_t U(Application_get_isBatchMode)() { return 0; } uint8_t U(Application_get_isPlaying)() { return 1; } int32_t U(Application_get_platform)() { return 2; } int32_t U(Application_get_systemLanguage)() { return sys_language(); } void U(Application_set_targetFrameRate)(int32_t) {}
void U(Screen_SetResolution_Int32_Int32_FullScreenMode_Int32)(int32_t, int32_t, int32_t, int32_t) {} static const V_UnityEngine_Resolution theRes = {SCREEN_W, SCREEN_H, 60}; void U(Screen_get_currentResolution_Injected)(intptr_t o) { *(V_UnityEngine_Resolution*)o = theRes; } float U(Screen_get_dpi)() { return 96; } uint8_t U(Screen_get_fullScreen)() { return 1; } int32_t U(Screen_get_fullScreenMode)() { return 1; } int32_t U(Screen_get_height)() { return SCREEN_H; } int32_t U(Screen_get_width)() { return SCREEN_W; } void U(Screen_set_fullScreen)(uint8_t) {}
Obj* U(Screen_get_resolutions)() { Obj* a = new_arr_(arr_type(&TI_UnityEngine_Resolution), 1); arr_data<V_UnityEngine_Resolution>(a)[0] = theRes; return a; }
void U(QualitySettings_set_vSyncCount)(int32_t) {} int32_t U(SortingLayer_GetLayerValueFromID)(int32_t) { return 0; } int32_t U(SystemInfo_GetCompatibleFormat)(int32_t f, int32_t) { return f; } int32_t U(SystemInfo_GetOperatingSystemFamily)() { return 2; } uint8_t U(SystemInfo_IsFormatSupported)(int32_t, int32_t) { return 1; } uint8_t U(SystemInfo_SupportsTextureFormatNative)(int32_t) { return 1; }
void U(Cursor_SetCursor_Injected)(Obj* t, intptr_t, int32_t) { g_pointer = (Texture*)raw(t); } int32_t U(Cursor_get_lockState)() { return 0; } void U(Display_GetRenderingExtImpl)(intptr_t, intptr_t w, intptr_t h) { *(int32_t*)w = SCREEN_W; *(int32_t*)h = SCREEN_H; } void U(Display_GetSystemExtImpl)(intptr_t, intptr_t w, intptr_t h) { *(int32_t*)w = SCREEN_W; *(int32_t*)h = SCREEN_H; } int32_t U(Display_RelativeMouseAtImpl)(int32_t x, int32_t y, intptr_t rx, intptr_t ry) { *(int32_t*)rx = x; *(int32_t*)ry = y; return 0; }
// ---- resources
Obj* U(ResourcesAPIInternal_Load)(Obj* p, Obj* t) { TypeInfo* k = type_info(NN(t)); UObj* o = res_load(str_to_utf8(NN(p)), k); if (!o) LOG("Resources.Load: nothing at %s", str_to_utf8(p).c_str()); return W(o); }
Obj* U(ResourcesAPIInternal_LoadAll)(Obj* p, Obj* t) { TypeInfo* k = type_info(NN(t)); std::vector<UObj*> v; res_all(str_to_utf8(NN(p)), k, v); Obj* a = new_arr_(arr_type(k), v.size()); for (size_t i = 0; i < v.size(); i++) arr_data<Obj*>(a)[i] = W(v[i]); return a; }
Obj* U(Resources_UnloadUnusedAssets)() { return gc_new(&TI_UnityEngine_AsyncOperation); }
// ---- random numbers: same generator as Unity
static uint32_t rs[4] = {1, 1812433254u, 3713160357u, 3109174145u}; static uint32_t rnd() { uint32_t t = rs[0] ^ (rs[0] << 11); rs[0] = rs[1]; rs[1] = rs[2]; rs[2] = rs[3]; return rs[3] = rs[3] ^ (rs[3] >> 19) ^ t ^ (t >> 8); } static float rndf() { return (rnd() & 0x7fffff) * 1.192093e-7f; }
void U(Random_InitState)(int32_t s) { rs[0] = (uint32_t)s; for (int i = 1; i < 4; i++) rs[i] = 1812433253u * rs[i - 1] + 1; } int32_t U(Random_RandomRangeInt)(int32_t a, int32_t b) { if (a == b) return a; uint32_t r = rnd(); return a < b ? (int32_t)(r % (uint32_t)(b - a)) + a : a - (int32_t)(r % (uint32_t)(a - b)); } float U(Random_Range_Single_Single)(float a, float b) { float t = rndf(); return a * t + (1 - t) * b; } float U(Random_get_value)() { return rndf(); }
// ---- log
static std::string text(Obj* o) { if (!o) return "Null"; std::string s; guard("ToString", [&] { s = str_to_utf8(System_String_Concat_Object_Object_Object(o, nullptr, nullptr)); }); return s; } static int nlog; static bool logOk() { return ++nlog < 2000; }
void U(Debug_Log_Object)(Obj* o) { if (logOk()) LOG("[log] %s", text(o).c_str()); } void U(Debug_Log_Object_Object)(Obj* o, Obj*) { U(Debug_Log_Object)(o); } void U(Debug_LogWarning_Object)(Obj* o) { if (logOk()) LOG("[warning] %s", text(o).c_str()); } void U(Debug_LogWarning_Object_Object)(Obj* o, Obj*) { U(Debug_LogWarning_Object)(o); } void U(Debug_LogError_Object)(Obj* o) { if (logOk()) LOG("[error] %s", text(o).c_str()); } void U(Debug_LogError_Object_Object)(Obj* o, Obj*) { U(Debug_LogError_Object)(o); }
static void fmtlog(const char* k, Obj* f, Obj* a) { if (logOk()) guard("LogFormat", [&] { LOG("[%s] %s", k, str_to_utf8(System_String_Format_String_System_Objectpp(f, a)).c_str()); }); }
void U(Debug_LogFormat_String_ObjectA)(Obj* f, Obj* a) { fmtlog("log", f, a); } void U(Debug_LogErrorFormat_String_ObjectA)(Obj* f, Obj* a) { fmtlog("error", f, a); } void U(Debug_LogErrorFormat_Object_String_ObjectA)(Obj*, Obj* f, Obj* a) { fmtlog("error", f, a); } void U(Debug_LogWarningFormat_Object_String_ObjectA)(Obj*, Obj* f, Obj* a) { fmtlog("warning", f, a); }
void U(Debug_LogException_Exception)(Obj* e) { if (e && logOk()) { LOG("[exception] %s", ex_text(e).c_str()); print_trace_for(e); } } void U(Debug_LogException_Exception_Object)(Obj* e, Obj*) { U(Debug_LogException_Exception)(e); }
// ---- PlayerPrefs (only strings are used)
static std::unordered_map<std::string, std::string> prefs; static bool prefsRead; static std::string prefsFile() { return persistent_dir() + "/prefs.txt"; }
static void prefs_read() { if (prefsRead) return; prefsRead = true; std::string t; if (!disk_read(prefsFile(), t)) return; auto line = [&](size_t& i) { size_t e = t.find('\n', i); std::string l = t.substr(i, e == std::string::npos ? e : e - i); i = e == std::string::npos ? t.size() : e + 1; if (!l.empty() && l.back() == '\r') l.pop_back(); return l; }; for (size_t i = 0; i < t.size();) { std::string k = line(i); if (i >= t.size() && t.back() != '\n') break; prefs[k] = line(i); } }
static void prefs_write() { std::string t; for (auto& e : prefs) t += e.first + "\n" + e.second + "\n"; disk_write(prefsFile(), std::move(t)); }
Obj* U(PlayerPrefs_GetString_String_String)(Obj* k, Obj* d) { prefs_read(); auto i = prefs.find(str_to_utf8(NN(k))); return i == prefs.end() ? d : str_utf8(i->second.c_str()); }
uint8_t U(PlayerPrefs_TrySetSetString)(Obj* k, Obj* v) { std::string s = v ? str_to_utf8(v) : ""; if (s.find('\n') != std::string::npos) return 1; pref_set(str_to_utf8(NN(k)).c_str(), s); return 1; }
}
std::string pref_get(const char* k, const std::string& def) { prefs_read(); auto i = prefs.find(k); return i == prefs.end() ? def : i->second; } void pref_set(const char* k, const std::string& v) { prefs_read(); auto i = prefs.find(k); if (i != prefs.end() && i->second == v) return; prefs[k] = v; prefs_write(); }
extern "C" {
// ---- things without a counterpart on the console
intptr_t U(Event_Internal_Create)(int32_t) { static int dummy; return (intptr_t)&dummy; } uint8_t U(Event_PopEvent)(Obj*) { return 0; } uint16_t U(Event_get_character)(Obj*) { return 0; } Obj* U(Event_get_commandName)(Obj*) { return str_utf8(""); } int32_t U(Event_get_keyCode)(Obj*) { return 0; } int32_t U(Event_get_modifiers)(Obj*) { return 0; } void U(Event_get_mousePosition_Injected)(Obj*, intptr_t o) { *(V2*)o = {0, 0}; } int32_t U(Event_get_rawType)(Obj*) { return 12; } int32_t U(Event_get_type)(Obj*) { return 12; }
Obj* U(GUIUtility_get_systemCopyBuffer)() { return str_utf8(""); } void U(GUIUtility_set_systemCopyBuffer)(Obj*) {} void U(UISystemProfilerApi_AddMarker)(Obj*, Obj*) {} void U(UISystemProfilerApi_BeginSample)(int32_t) {} void U(UISystemProfilerApi_EndSample)(int32_t) {} uint8_t U(U2D_SpriteAtlas_CanBindTo)(Obj*, Obj*) { return 0; }
void U(TouchScreenKeyboard_GetSelection)(intptr_t a, intptr_t b) { *(int32_t*)a = *(int32_t*)b = 0; } void U(TouchScreenKeyboard_SetSelection)(int32_t, int32_t) {} intptr_t U(TouchScreenKeyboard_TouchScreenKeyboard_InternalConstructorHelper)(intptr_t, Obj*, Obj*) { return 0; } uint8_t U(TouchScreenKeyboard_get_active)(Obj*) { return 0; } uint8_t U(TouchScreenKeyboard_get_canGetSelection)(Obj*) { return 0; } uint8_t U(TouchScreenKeyboard_get_canSetSelection)(Obj*) { return 0; } int32_t U(TouchScreenKeyboard_get_status)(Obj*) { return 1; } Obj* U(TouchScreenKeyboard_get_text)(Obj*) { return str_utf8(""); } void U(TouchScreenKeyboard_set_active)(Obj*, uint8_t) {} void U(TouchScreenKeyboard_set_hideInput)(uint8_t) {} void U(TouchScreenKeyboard_set_text)(Obj*, Obj*) {}
uint8_t U(Experimental_Rendering_GraphicsFormatUtility_CanDecompressFormat_GraphicsFormat)(int32_t) { return 1; } int32_t U(Experimental_Rendering_GraphicsFormatUtility_GetGraphicsFormat_RenderTextureFormat_RenderTextureReadWrite)(int32_t, int32_t) { return 8; } int32_t U(Experimental_Rendering_GraphicsFormatUtility_GetGraphicsFormat_TextureFormat_Boolean)(int32_t, uint8_t) { return 8; } uint8_t U(Experimental_Rendering_GraphicsFormatUtility_IsCompressedTextureFormat)(int32_t) { return 0; } uint8_t U(Experimental_Rendering_GraphicsFormatUtility_IsCrunchFormat)(int32_t) { return 0; } uint8_t U(Experimental_Rendering_GraphicsFormatUtility_IsSRGBFormat)(int32_t) { return 0; }
intptr_t Unity_Profiling_LowLevel_Unsafe_ProfilerUnsafeUtility_CreateMarker_String_UInt16_MarkerFlags_Int32(Obj*, uint16_t, uint16_t, int32_t) { return 0; }
// Steam is not there: the game counts its play time locally
uint8_t SteamManager_get_Initialized() { return 0; } uint8_t Steamworks_SteamUserStats_GetStat_String_Int32R(Obj*, intptr_t p) { *(int32_t*)p = 0; return 0; } uint8_t Steamworks_SteamUserStats_SetStat_String_Int32(Obj*, int32_t) { return 0; } uint8_t Steamworks_SteamUserStats_StoreStats() { return 0; }
}
