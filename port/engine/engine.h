// The port's engine: native side of Unity's objects. One managed wrapper object belongs to every native object.
#pragma once
#include "rtapi.h"
#include "natives.h"
#include "unity_types.h"
#include <algorithm>
#include <memory>
#include <functional>
#include <unordered_map>
struct Spread { size_t operator()(uint64_t k) const { const uint32_t h = (uint32_t)k * 0x9e3779b1u + (uint32_t)(k >> 32) * 0x85ebca6bu; return h ^ h >> 16; } }; // for tables with keys of 64 bits: on a 32-bit console the standard one only looks at the lower half, and all sizes of a letter end up in the same place
#define U(n) UnityEngine_##n
#define API extern "C"

enum Cls { C_GameObject = 1, C_Transform = 4, C_Camera = 20, C_Material = 21, C_MeshRenderer = 23, C_Texture2D = 28, C_MeshFilter = 33, C_Mesh = 43, C_Shader = 48, C_TextAsset = 49,
  C_Rigidbody2D = 50, C_CircleCollider2D = 58, C_PolygonCollider2D = 60, C_BoxCollider2D = 61, C_CapsuleCollider2D = 70, C_AnimationClip = 74, C_AudioListener = 81, C_AudioSource = 82,
  C_AudioClip = 83, C_RenderTexture = 84, C_AnimatorController = 91, C_Animator = 95, C_TrailRenderer = 96, C_Mono = 114, C_MonoScript = 115, C_Font = 128, C_ParticleSystem = 198,
  C_ParticleSystemRenderer = 199, C_SpriteRenderer = 212, C_Sprite = 213, C_CanvasRenderer = 222, C_Canvas = 223, C_RectTransform = 224, C_CanvasGroup = 225, C_PlayableDirector = 320, C_SpriteMask = 331 };

struct SFile; struct GameObject; struct Transform; struct Canvas; struct UObj;
typedef void (*RefFn)(UObj*& r);
struct UObj {                              // the managed m_CachedPtr points here; the instance id is read from C#. Ids are used again, born only grows: it gives the order of age
  int32_t id = 0; uint16_t cls = 0; bool loaded = true, dead = false, asset = false; uint8_t hide = 0; bool loose = false, used = false; /* loose: made while the game runs, or left over from a place's file; goes when nothing refers to it, see free_unused() */
  Obj* m = nullptr; TypeInfo* mt = nullptr; SFile* sf = nullptr; uint32_t born = 0; int64_t pid = 0; UObj* twin = nullptr; // twin: the copy, while cloning
  virtual ~UObj() {}
  virtual void read(Rd&) {}                // fill from serialized data
  virtual UObj* dup() { return nullptr; }  // copy of the native state
  virtual void refs(RefFn) {}              // visits references to other objects
  virtual void scrub() {}                  // forgets destroyed objects that refs() does not visit
  virtual void shrink() {}                 // frees big buffers of a destroyed object
  virtual std::string* nm() { return nullptr; }
};
struct Named : UObj { std::string name; std::string* nm() override { return &name; } };
struct Comp : UObj { GameObject* go = nullptr; bool enabled = true, on = false; void refs(RefFn f) override { f((UObj*&)go); } virtual void on_enable() {} virtual void on_disable() {} virtual void on_destroy() {} };
struct GameObject : Named {
  std::vector<Comp*> comps; Transform* tr = nullptr; int layer = 0; uint16_t tag = 0; bool self = true, active = false, keep = false, inScene = false, listed = false; GameObject *sameNext = nullptr, *samePrev = nullptr; uint32_t nameKey = 0; /* the list of things with the same name, see go_named */ uint8_t veil = 0; // veil: the port has its own version of it; alive, but neither seen nor touched. Above 1: that version is drawn at its place, as layer number veil
  void read(Rd&) override; UObj* dup() override; void refs(RefFn f) override; void scrub() override { comps.erase(std::remove(comps.begin(), comps.end(), nullptr), comps.end()); }
};

// ---- math
static inline V2 operator+(V2 a, V2 b) { return {a.x + b.x, a.y + b.y}; } static inline V2 operator-(V2 a, V2 b) { return {a.x - b.x, a.y - b.y}; } static inline V2 operator*(V2 a, V2 b) { return {a.x * b.x, a.y * b.y}; } static inline V2 operator*(V2 a, float s) { return {a.x * s, a.y * s}; }
static inline bool operator==(V2 a, V2 b) { return a.x == b.x && a.y == b.y; } static inline bool operator!=(V2 a, V2 b) { return !(a == b); }
static inline V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; } static inline V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; } static inline V3 operator*(V3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; } static inline V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; } static inline float len(V3 a) { return sqrtf(dot(a, a)); }
static inline V3 norm(V3 a) { float l = len(a); return l > 1e-5f ? a * (1 / l) : V3{0, 0, 0}; } static inline float clamp01(float v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
struct Aff { V3 x{1, 0, 0}, y{0, 1, 0}, z{0, 0, 1}, t{0, 0, 0}; V3 pt(V3 p) const { return x * p.x + y * p.y + z * p.z + t; } V3 dir(V3 p) const { return x * p.x + y * p.y + z * p.z; } }; // columns
Aff mul(const Aff& a, const Aff& b); Aff inverse(const Aff& a); Aff trs(V3 t, V4 q, V3 s); V4 qmul(V4 a, V4 b); V4 qinv(V4 q); V3 qrot(V4 q, V3 v); V4 euler(V3 degrees); V3 to_euler(V4 q); V4 slerp(V4 a, V4 b, float t);

// ---- transforms; RectTransform is a Transform with rect == true
struct DrawParts { int layer = 0; std::vector<std::pair<int, struct Texture*>> tex; }; // Live2D: which picture each part of a model uses
struct Transform : Comp {
  std::shared_ptr<DrawParts> parts;
  V3 lp{0, 0, 0}, ls{1, 1, 1}; V4 lr{0, 0, 0, 1}; Transform* parent = nullptr; std::vector<Transform*> kids; bool rect = false, dirty = true, driven = false; uint32_t moved = 0;
  V2 amin{.5f, .5f}, amax{.5f, .5f}, apos{0, 0}, size{100, 100}, pivot{.5f, .5f}, rsz{0, 0}, r_piv{-9, -9}; Aff w;
  void read(Rd&) override; UObj* dup() override; void refs(RefFn f) override;
  const Aff& world(); void touch(); V4 wrot(); V3 lossy(); void place(bool notify = true); void set_lp(V3 p); int index() { auto& k = parent->kids; return (int)(std::find(k.begin(), k.end(), this) - k.begin()); }
  V4 r() { return {-pivot.x * rsz.x, -pivot.y * rsz.y, rsz.x, rsz.y}; } // rect: x, y, width, height
};
void set_parent(Transform* t, Transform* p, bool keepWorld);

// ---- scripts
enum Msg { M_Awake, M_Start, M_OnEnable, M_OnDisable, M_OnDestroy, M_Update, M_LateUpdate, M_FixedUpdate, M_RectDim, M_ParentChanged, M_BeforeParentChanged, M_ChildrenChanged, M_CanvasGroup, M_CanvasHierarchy, M_AnimProps, M_AfterDeserialize, M_TriggerEnter, M_TriggerExit, M_TriggerStay, M_CollEnter, M_CollExit, M_CollStay, M_MouseDown, M_MouseUp, M_MouseEnter, M_MouseExit, M_MouseOver, M_MouseDrag, M_MouseUpAsButton, M_Quit, M_BecameVisible, M_BecameInvisible, M_COUNT };
struct ScriptInfo { const MethodMeta* m[M_COUNT]; int order = 0; }; ScriptInfo* script_info(TypeInfo* k);
struct Mono : Comp { bool awake = false, started = false; uint8_t listed = 0; std::string aname; std::string* nm() override { return go ? nullptr : &aname; } void read(Rd&) override; UObj* dup() override; };
struct Coroutine; extern int g_frame, g_names, g_moves, g_parts, g_woken; /* count the changes of names, of the order of the objects, of their components; parts switched on in this picture */ extern "C" void so_enable(Mono* m); void comp_enabled(Comp* c, bool e); void refresh_active(GameObject* g); void run_destroys(float dt); void activate_scene(std::vector<Transform*>& roots); void objects_init(); void data_open(const std::string& dir); void to_rect(Transform* t); extern "C" { GameObject* find_go(const std::string& name); Transform* find_child_path(Transform* t, const std::string& p); }

// ---- serialized files
struct SFile {
  struct Type { int32_t cls; int16_t script; TypeInfo* ti; bool looked, drop; uint8_t part; }; struct Rec { int64_t pid; uint32_t off, size; uint16_t type; };
  std::string name; struct DataFile* fp = nullptr; int first = -1; /* its first piece in objects.pack */ int64_t size = 0; uint64_t base = 0; int fid = 0; std::vector<Type> types; std::vector<Rec> recs; std::vector<UObj*> inst; std::vector<PP> scripts; std::vector<std::string> extn; std::vector<SFile*> ext;
  int find(int64_t pid) const; UObj* get(PP p); UObj* at(int i); const uint8_t* bytes(int i, std::vector<uint8_t>& tmp); TypeInfo* script_of(int i); int cls_of(int i) { return types[recs[i].type].cls; }
};
extern std::string g_data; bool objects_packed(); /* the data comes from objects.pack */ SFile* sfile(const std::string& name); void load_now(UObj* o); void load_pending(); extern SFile* g_cur; // g_cur: file whose object is being read
UObj* res_load(const std::string& path, TypeInfo* t); void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out, bool load = true); /* load: reads them, otherwise only which ones there are */ const std::vector<std::string>& build_scenes(); const std::string& tag_name(int t); int tag_id(const std::string& s);
void read_fields(Rd& r, uint8_t* p, TypeInfo* k, SFile* sf); void copy_fields(uint8_t* d, const uint8_t* s, TypeInfo* k); void after_deserialize(); void share_event(Obj* o, TypeInfo* k); TypeInfo* class_ti(int cls); UObj* make_native(int cls);

// ---- object bookkeeping
void adopt(UObj* o, int cls, TypeInfo* mt); void forget(UObj* o); UObj* by_id(int id); extern std::vector<UObj*> g_objs; const std::vector<Mono*>& monos_of(TypeInfo* k); /* the living scripts of exactly this class, in the order of their numbers */ void go_named(GameObject* g); /* to be called whenever a thing gets its name */ void each_class(const std::function<void(TypeInfo*, const std::vector<Mono*>&)>& f); /* all classes that have living scripts */ std::vector<GameObject*> gos_named(const char* name); // in the order of their numbers
Obj* W(UObj* o); // managed wrapper
static inline UObj* raw(Obj* m) { return m ? (UObj*)((O_UnityEngine_Object*)m)->f_m_CachedPtr : nullptr; }
static inline UObj* nat(Obj* m) { UObj* o = raw(NN(m)); if (UNLIKELY(!o)) throw_ex(&TI_System_NullReferenceException, "the object has been destroyed"); if (UNLIKELY(!o->loaded)) load_now(o); return o; }
template <class T> static inline T* N(Obj* m) { return static_cast<T*>(nat(m)); }
template <class T> static inline T* NZ(Obj* m) { UObj* o = raw(m); if (o && !o->loaded) load_now(o); return static_cast<T*>(o); }
template <class T> static inline T* L(T* o) { if (o && UNLIKELY(!o->loaded)) load_now(o); return o; } // makes sure it is loaded
Comp* find_comp(GameObject* g, TypeInfo* t); template <class T> static inline T* comp(GameObject* g, int cls) { for (Comp* c : g->comps) if (c->cls == cls) return static_cast<T*>(L(c)); return nullptr; }
GameObject* new_go(const std::string& name); Comp* add_comp(GameObject* g, TypeInfo* t); UObj* clone(UObj* src, Transform* parent, const V3* pos, const V4* rot); void destroy_now(UObj* o); void destroy_later(UObj* o, float t); void set_active(GameObject* g, bool on); void activate_new(GameObject* root);
bool call0(Comp* self, Obj* obj, const MethodMeta* m); bool call1(Comp* self, Obj* obj, const MethodMeta* m, Obj* arg); void send(GameObject* g, Msg m, Obj* arg = nullptr); void send_down(Transform* t, Msg m); void guard(const char* what, const std::function<void()>& f);
template <class F> static void each_go(Transform* t, F f) { f(t->go); for (size_t i = 0; i < t->kids.size(); i++) each_go(t->kids[i], f); }

// ---- time, loop, scenes
struct TimeState { double time = 0, unscaled = 0, real = 0, fixed = 0; float dt = 0, udt = 0, scale = 1, fdt = .02f, smooth = .016f; bool inFixed = false; }; extern TimeState T_; extern float g_scale_max;
constexpr int SCREEN_W = 1920, SCREEN_H = 1080; double real_now(); int sys_language(); void run_init(int when); void scene_request(int i); int scene_pending(); void invoke_forget(UObj* o);
void input_frame(); void input_mouse_events(); void physics_step(float dt); void anim_update(float dt); void audio_update(); void canvases_layout(); void render_frame();
void loop_init(); void loop_frame(float dt); extern bool g_quit; extern std::vector<Transform*> g_roots; void coroutines_run(int phase); void co_hurry(Mono* m); /* what this script waits for has passed now */ float wait_of(Mono* m, float seconds); /* fixes.cpp */ void co_start(Mono* m, Obj* e); void co_stop_all(Comp* c); Obj* co_mark(); void invoke_run(); const std::string& scene_name(); void script_listen(Mono* m, bool on); void l2d_listen(Mono* m, bool on);
extern "C" Obj* U(MonoBehaviour_StartCoroutineManaged2)(Obj* self, Obj* e);
