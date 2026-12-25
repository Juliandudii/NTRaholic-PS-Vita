// Pointer, buttons and keys as Unity's Input class shows them, and the OnMouse... messages.
#include "gfx.h"
#include "parts.h"
#include "input.h"
extern Mono* g_now; bool g_padLog;
struct Key { bool want = false, tapped = false, now = false, down = false, up = false; void set(bool d) { if (d) tapped = true; want = d; } void frame() { bool n = want || tapped; tapped = false; down = n && !now; up = !n && now; now = n; } };
static std::unordered_map<int, Key> keys; static Key mouse[3]; static V2 pos{SCREEN_W / 2.f, SCREEN_H / 2.f}, posWant = pos; static float wheel, wheelWant; static bool anyDown; static float axis[2];
static const std::pair<const char*, int> names[] = {{"space", 32}, {"return", 13}, {"escape", 27}, {"w", 119}, {"a", 97}, {"s", 115}, {"d", 100}, {"up", 273}, {"down", 274}, {"right", 275}, {"left", 276}, {"left shift", 304}, {"tab", 9}, {"backspace", 8}, {"left ctrl", 306}};
static int code_of(const char* n) { for (auto& k : names) if (!strcasecmp(k.first, n)) return k.second; return 0; }
void pad_mouse(float x, float y) { posWant = {x, y}; } void pad_mouse_button(int b, bool d) { if (b >= 0 && b < 3) mouse[b].set(d); } void pad_key(const char* n, bool d) { if (int c = code_of(n)) keys[c].set(d); } void pad_wheel(float y) { wheelWant += y; } void pad_where(float& x, float& y) { x = pos.x; y = pos.y; }
static Key none; static Key& key(int c) { if (c >= 323 && c < 326) return mouse[c - 323]; auto i = keys.find(c); return i == keys.end() ? none : i->second; }
void input_frame() { pos = posWant; wheel = wheelWant; wheelWant = 0; anyDown = false; for (auto& k : keys) { k.second.frame(); anyDown |= k.second.down; } for (Key& m : mouse) { m.frame(); anyDown |= m.down; } float want[2] = {(float)((key(275).now || key(100).now) - (key(276).now || key(97).now)), (float)((key(273).now || key(119).now) - (key(274).now || key(115).now))}; for (int i = 0; i < 2; i++) { if (axis[i] * want[i] < 0) axis[i] = 0; float d = 3 * T_.dt; axis[i] += std::max(-d, std::min(d, want[i] - axis[i])); } }

// OnMouseDown and the like go to the object with the topmost collider under the pointer
static bool has_mouse(GameObject* g) { for (Comp* c : g->comps) if (c->cls == C_Mono) { ScriptInfo* s = script_info(c->mt); for (int m = M_MouseDown; m <= M_MouseUpAsButton; m++) if (s->m[m]) return true; } return false; }
static int lastId, downId; static GameObject* obj(int id) { UObj* o = id ? by_id(id) : nullptr; return o && !o->dead && o->cls == C_GameObject ? (GameObject*)o : nullptr; }
static GameObject* object_at(V2 p) { GameObject* hit = nullptr; if (p.x >= 0 && p.y >= 0 && p.x < SCREEN_W && p.y < SCREEN_H) for (Camera* c : cams_sorted()) { if (L(c)->target) continue; /* it draws into a picture: Unity leaves it out, too */ V3 w = cam_screen_to_world(c, {p.x, p.y, 0}); if (GameObject* g = pick2d(c, {w.x, w.y}, has_mouse)) hit = g; else if (c->clear == 1 || c->clear == 2) hit = nullptr; } return hit; }
GameObject* mouse_top(V2 p) { return object_at(p); } GameObject* mouse_target(V2 p) { GameObject* g = object_at(p); return g && has_mouse(g) ? g : nullptr; } void mouse_boxes(std::vector<std::pair<GameObject*, V4>>& out) { col_boxes(out, has_mouse); }
void input_mouse_events() {
  GameObject* g = object_at(pos); int hit = g ? g->id : 0;
  auto say = [](int id, Msg m) { if (GameObject* g = obj(id)) if (g->active) send(g, m); };
  if (mouse[0].down) { if (hit) { downId = hit; say(hit, M_MouseDown); } } else if (!mouse[0].now) { if (downId) { int d = downId; downId = 0; if (hit == d) say(d, M_MouseUpAsButton); say(d, M_MouseUp); } } else if (downId) say(downId, M_MouseDrag);
  if (hit == lastId) { if (hit) say(hit, M_MouseOver); } else { int l = lastId; lastId = hit; if (l) say(l, M_MouseExit); if (hit) { say(hit, M_MouseEnter); say(hit, M_MouseOver); } } }
bool pressable(TypeInfo* t) { for (; t; t = t->base) { if (!strcmp(t->name, "Selectable")) return true; for (int i = 0; i < t->nitfs; i++) if (!strcmp(t->itfs[i].itf->name, "IPointerClickHandler") || !strcmp(t->itfs[i].itf->name, "IPointerDownHandler")) return true; } return false; }
GameObject* hovered() { GameObject* g = nullptr; guard("pointer", [&] { Obj* es = UnityEngine_EventSystems_EventSystem_get_current(); Obj* im = es ? UnityEngine_EventSystems_EventSystem_get_currentInputModule(es) : nullptr; if (!im || !isinst_(im, &TI_UnityEngine_EventSystems_PointerInputModule)) return; Obj* d = UnityEngine_EventSystems_PointerInputModule_GetLastPointerEventData(im, -1); if (d) g = (GameObject*)raw(((O_UnityEngine_EventSystems_PointerEventData*)d)->f__pointerEnter_k__BackingField); }); return g; } // the interface element under the pointer
bool pad_story_tap() {
  bool story = false; for (TypeInfo* k : {&TI_story_scripter, &TI_play_back_controller}) for (Mono* m : monos_of(k)) story |= m->on; if (!story || obj(lastId)) return false; GameObject* g = hovered();
  for (Transform* t = g ? g->tr : nullptr; t; t = t->parent) for (Comp* c : t->go->comps) if (c->cls == C_Mono && c->enabled && pressable(c->mt)) return false; return true; }
extern "C" {
float U(Input_GetAxis)(Obj* n) { std::string s = str_to_utf8(NN(n)); if (s == "Horizontal") return axis[0]; if (s == "Vertical") return axis[1]; if (s == "Mouse ScrollWheel") return wheel * .1f; return 0; }
float U(Input_GetAxisRaw)(Obj* n) { std::string s = str_to_utf8(NN(n)); if (s == "Horizontal") return (float)((key(275).now || key(100).now) - (key(276).now || key(97).now)); if (s == "Vertical") return (float)((key(273).now || key(119).now) - (key(274).now || key(115).now)); if (s == "Mouse ScrollWheel") return wheel * .1f; return 0; }
uint8_t U(Input_GetButtonDown)(Obj* n) { std::string s = str_to_utf8(NN(n)); if (s == "Submit") return key(13).down; /* not the space key: on the Vita that is the triangle button, which would press the last used button again */ if (s == "Cancel") return key(27).down; if (s == "Jump") return key(32).down; if (s == "Fire1") return mouse[0].down || key(306).down; return 0; }
uint8_t U(Input_GetKeyDownInt)(int32_t c) { return key(c).down; } uint8_t U(Input_GetKeyInt)(int32_t c) { return key(c).now; } uint8_t U(Input_GetKeyDownString)(Obj* n) { return key(code_of(str_to_utf8(NN(n)).c_str())).down; }
uint8_t U(Input_GetMouseButton)(int32_t b) { return b >= 0 && b < 3 && mouse[b].now; } uint8_t U(Input_GetMouseButtonDown)(int32_t b) { if (b == 1 && g_now && g_now->mt == &TI_camera_movement && pad_cam_asks()) return 1; return b >= 0 && b < 3 && mouse[b].down; } uint8_t U(Input_GetMouseButtonUp)(int32_t b) { return b >= 0 && b < 3 && mouse[b].up; }
uint8_t U(Input_get_anyKeyDown)() { return anyDown; } Obj* U(Input_get_compositionString)() { return str_utf8(""); } void U(Input_get_mousePosition_Injected)(intptr_t r) { V3 p{pos.x, pos.y, 0}; if (g_now && g_now->mt == &TI_camera_movement) pad_cam_place(p.x, p.y); *(V3*)r = p; } uint8_t U(Input_get_mousePresent)() { return 1; } void U(Input_get_mouseScrollDelta_Injected)(intptr_t r) { float w = wheel; if (g_now) pad_scroll_read(w); *(V2*)r = {0, w}; }
void U(Input_GetTouch_Injected)(int32_t, intptr_t r) { memset((void*)r, 0, sizeof(V_UnityEngine_Touch)); } int32_t U(Input_get_touchCount)() { return 0; } uint8_t U(Input_get_touchSupported)() { return 0; } void U(Input_set_compositionCursorPos_Injected)(intptr_t) {} void U(Input_set_imeCompositionMode)(int32_t) {}
}
