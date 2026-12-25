// What the port changes in the game to fit the console. Pictures with a number of the game's own are swapped when they are read (gfx.cpp);
// here: words in the text tables (tailor/texts.tsv), the guides' layout, the controls page of the help book, the settings row for the pointer.
#include "gfx.h"
#include "sys.h"
#include "tailor.h"
#include "app.h"
#include "land.h"
struct Change { std::string table, key, old, now; int lang; }; static std::vector<Change> changes; static bool swapped_;
static void put_all(std::string& s, const std::string& a, const std::string& b) { for (size_t i = 0; (i = s.find(a, i)) != std::string::npos; i += b.size()) s.replace(i, a.size(), b); }
bool tailor_open(const std::string& dir, bool swapped) {
  swapped_ = swapped; bool ok = port_open(dir + "/port.pack", swapped); if (ok) land_open(dir + "/land.pack"); DataFile f; if (!f.open(dir + "/texts.tsv")) { LOG("no texts.tsv in %s", dir.c_str()); return false; } std::string t((size_t)f.size, 0); if (!f.read(0, &t[0], t.size())) return false;
  static const char* const lang[] = {"en", "tw", "cn", "ja", "ko"}; // {X}: glyphs of the port's fonts in the private area from U+E000: cross, circle, triangle, square, L, R, D-pad, left and right stick
  static const std::pair<const char*, const char*> keys[] = {{"{OK}", "\ue000"}, {"{BACK}", "\ue001"}, {"{T}", "\ue002"}, {"{S}", "\ue003"}, {"{L}", "\ue004"}, {"{R}", "\ue005"}, {"{PAD}", "\ue006"}, {"{LS}", "\ue007"}, {"{RS}", "\ue008"}};
  for (size_t i = 0; i < t.size();) { size_t e = t.find('\n', i); if (e == std::string::npos) e = t.size(); std::vector<std::string> c(1); for (size_t k = i; k < e; k++) if (t[k] == '\t') c.emplace_back(); else if (t[k] != '\r') c.back() += t[k]; i = e + 1; if (c.size() != 5) continue;
    Change h{c[0], c[1], c[3], c[4], -1}; for (int k = 0; k < 5; k++) if (c[2] == lang[k]) h.lang = k; if (h.lang < 0) continue; for (auto& k : keys) { const char* g = k.second; if (swapped && k.first[1] == 'O') g = "\ue001"; if (swapped && k.first[1] == 'B') g = "\ue000"; put_all(h.now, k.first, g); } changes.push_back(h); }
  return ok; }
// The tables are three lists of terms (I2 Localization): "Loc/LocTableUI", "LocTableInk" and "LocTableScript" in the menu scene
void tailor_texts(Mono* source) {
  const std::string& on = source->go->name; std::string table = on == "LocTableUI" ? "UITable" : on == "LocTableInk" ? "InkTable" : on == "LocTableScript" ? "ScriptTable" : ""; std::unordered_map<std::string, std::vector<Change*>> todo; for (Change& c : changes) if (c.table == table) todo[c.key].push_back(&c); if (todo.empty()) return;
  auto* src = (O_I2_Loc_LanguageSourceData*)((O_I2_Loc_LanguageSource*)W(source))->f_mSource; if (!src) return; ListObj *terms = (ListObj*)src->f_mTerms, *langs = (ListObj*)src->f_mLanguages; if (!terms || !langs) return;
  static const char* const names[] = {"English", "Chinese (Traditional)", "Chinese (Simplified)", "Japanese", "Korean"}; int col[5] = {-1, -1, -1, -1, -1}; for (int i = 0; i < langs->size; i++) { std::string n = str_to_utf8(((O_I2_Loc_LanguageData*)arr_data<Obj*>(langs->items)[i])->f_Name); for (int k = 0; k < 5; k++) if (n == names[k]) col[k] = i; }
  int done = 0, lost = 0; for (int i = 0; i < terms->size; i++) { auto* t = (O_I2_Loc_TermData*)arr_data<Obj*>(terms->items)[i]; if (!t || !t->f_Term) continue; auto f = todo.find(str_to_utf8(t->f_Term)); if (f == todo.end()) continue;
    for (Change* c : f->second) { int k = col[c->lang]; if (k < 0 || !t->f_Languages || k >= LEN(t->f_Languages)) { lost++; continue; } Obj*& cell = arr_data<Obj*>(t->f_Languages)[k]; std::string v = cell ? str_to_utf8(cell) : "", w = v; if (c->old == "*") w = c->now; else put_all(w, c->old, c->now); if (w == v) { lost++; continue; } cell = str_utf8(w.c_str()); done++; } todo.erase(f); }
  int fresh = 0; for (auto& f : todo) { auto* t = (O_I2_Loc_TermData*)gc_new(&TI_I2_Loc_TermData); t->f_Term = str_utf8(f.first.c_str()); t->f_Languages = new_arr_(arr_type(&TI_System_String), langs->size); t->f_Flags = new_arr_(arr_type(&TI_System_Byte), langs->size); for (int i = 0; i < langs->size; i++) arr_data<Obj*>(t->f_Languages)[i] = str_utf8(""); for (Change* c : f.second) if (col[c->lang] >= 0) arr_data<Obj*>(t->f_Languages)[col[c->lang]] = str_utf8(c->now.c_str()); int n = terms->size; Obj* a = new_arr_(terms->items->klass, n + 1); memcpy(arr_data<Obj*>(a), arr_data<Obj*>(terms->items), n * sizeof(Obj*)); arr_data<Obj*>(a)[n] = t; terms->items = a; terms->size = n + 1; terms->version++; fresh++; }
  LOG("%s: %d cells changed for the console, %d new rows%s", table.c_str(), done, fresh, lost ? (", " + std::to_string(lost) + " words NOT found").c_str() : ""); }

// ---- objects of the scenes
static Transform* kid(Transform* t, const std::string& n) { if (t) for (Transform* k : t->kids) if (k->go->name == n) return k; return nullptr; }
static Transform* at(const std::string& path, bool quiet = false) { size_t i = path.find('/'); for (Transform* r : g_roots) { if (r->dead || r->go->name != path.substr(0, i)) continue; Transform* t = r; size_t b = i; while (t && b != std::string::npos) { size_t e = path.find('/', b + 1); t = kid(t, path.substr(b + 1, e == std::string::npos ? e : e - b - 1)); b = e; } if (t) return t; } if (!quiet) LOG("tailor: no object %s", path.c_str()); return nullptr; }
template <class T> static T* comp(Transform* t, TypeInfo* k) { if (t) for (Comp* c : t->go->comps) if (c->cls == C_Mono && is_a(c->mt, k)) return (T*)W(c); return nullptr; }
static void image(Transform* t, const char* pic) { if (auto* i = comp<O_UnityEngine_UI_Image>(t, &TI_UnityEngine_UI_Image)) if (Sprite* s = port_sprite(pic)) i->f_m_Sprite = W(s); }
static void term(Transform* t, const char* k) { if (auto* l = comp<O_I2_Loc_Localize>(t, &TI_I2_Loc_Localize)) l->f_mTerm = str_utf8(k); }
// middle at (x, y) from the parent's middle, or moved by (x, y); own size
static void put(Transform* t, float x, float y, float w, float h) { if (!t) return; t->amin = t->amax = t->pivot = {.5f, .5f}; t->apos = {x, y}; t->size = {w, h}; t->ls = {1, 1, 1}; t->lr = {0, 0, 0, 1}; t->place(); t->touch(); }
static void move(Transform* t, float dx, float dy, float w = 0, float h = 0) { if (!t) return; if (w) { V4 r = t->r(); V2 c{t->apos.x + (r.x + r.z / 2) * t->ls.x, t->apos.y + (r.y + r.w / 2) * t->ls.y}; t->ls = {1, 1, 1}; t->size = {t->size.x + w - r.z, t->size.y + h - r.w}; t->apos = {c.x - (.5f - t->pivot.x) * w, c.y - (.5f - t->pivot.y) * h}; } t->apos = t->apos + V2{dx, dy}; t->place(); t->touch(); }

// the help book's page about the mouse becomes a page about all controls
static void controls_page(Transform* page) {
  if (!page) return; Transform *box = kid(page, "time"), *pic = kid(box, "Image"), *txt = kid(box, "Text"); if (!pic || !txt) { LOG("tailor: the help page looks different"); return; } for (const char* n : {"Image (1)", "Text (1)"}) if (Transform* t = kid(box, n)) set_active(t->go, false);
  static const char* const rows[8][2] = {{"help_ok", "help_book/21"}, {"help_back", "vita/1"}, {"help_stickl", "vita/2"}, {"help_dpad", "vita/3"}, {"help_stickr", "help_book/30"}, {"help_shoulders", "vita/4"}, {"help_story", "vita/5"}, {"help_start", "vita/6"}};
  std::vector<Transform*> p{pic}, t{txt}; for (int i = 1; i < 8; i++) { p.push_back(((GameObject*)clone(pic->go, page, nullptr, nullptr))->tr); t.push_back(((GameObject*)clone(txt->go, page, nullptr, nullptr))->tr); } set_parent(pic, page, false); set_parent(txt, page, false); // out of the box, which is magnified
  // .84 and -1.74 bring the page's middle to a whole pixel of the console's screen
  for (int i = 0; i < 8; i++) { float x = i < 4 ? -790.f : 30.f, y = 206.f - i % 4 * 156.f; image(p[i], rows[i][0]); put(p[i], x + 100.84f, y - 1.74f, 128, 128); term(t[i], rows[i][1]); put(t[i], x + 480.84f, y - 1.74f, 590, 152); if (auto* k = comp<O_UnityEngine_UI_Text>(t[i], &TI_UnityEngine_UI_Text)) { auto* f = (O_UnityEngine_UI_FontData*)k->f_m_FontData; f->f_m_Alignment = 3; f->f_m_BestFit = 0; f->f_m_FontSize = 37; f->f_m_VerticalOverflow = 1; } } }
// The phone in the corner: larger icons, and it comes closer while one of its own small pages (settings, save, load) is open. Its lower right corner stays in place.
static struct { Transform* t = nullptr; V2 pos; V3 scale; float now = 1; } phone;
static void phone_find() { phone.t = nullptr; for (const char* p : {"UI/All UI/UI/idle_ui/expand_phone", "All UI/UI/idle_ui/expand_phone"}) if (Transform* t = at(p, true)) { if (!t->rect) return; phone.t = t; phone.pos = t->apos; phone.scale = t->ls; phone.now = 1; return; } }
static void signs() { // beside the way of the delivery ride: the button to press, or a tapping hand for players who use the touch screen
  static int of = -1; static Sprite* s; static Texture *a, *b; static bool touch; Sprite *t = port_sprite("sign_tap"), *f = port_sprite("sign_fast"); if (!t || !f) return;
  if (of != g_sceneNo) { if (g_frame % 16) return; /* read from the card when it is needed first */ s = nullptr; for (UObj* o : g_objs) if (o && !o->dead && o->cls == C_Sprite && ((Sprite*)o)->mirror) s = (Sprite*)o; if (!s) return; of = g_sceneNo; if (s->tex != t->tex) { a = s->tex; b = s->mirror->tex; touch = false; } }
  bool want = g_ownUi && !ui_pads; if (want == touch) return; touch = want; s->tex = want ? t->tex : a; s->mirror->tex = want ? f->tex : b; }
static void story_ahead(); static void story_soon(const std::string& name, const std::string& voices);
void tailor_frame(float dt) {
  story_ahead();
  if (scene_name() == build_scenes()[5]) signs();
  Transform* t = phone.t; if (!t) return; if (t->dead) { phone.t = nullptr; return; } bool page = false; for (Transform* k : t->kids) page |= k->go->self && (k->go->name == "setting_phone" || k->go->name == "save" || k->go->name == "load");
  if (Transform* l = kid(t, "content_name")) if ((l->ls.x == 0) != page) { l->ls = page ? V3{0, 0, 0} : V3{1, 1, 1}; l->touch(); } // the name of the icon under the pointer
  float to = page ? 1.65f : 1.2f; if (phone.now == to) return; float z = phone.now == 1 ? to : phone.now + (to - phone.now) * (1 - expf(-dt * 18)); if (fabsf(z - to) < .003f) z = to; phone.now = z;
  V4 r = t->r(); t->ls = {phone.scale.x * z, phone.scale.y * z, phone.scale.z}; t->apos = {phone.pos.x + (r.x + r.z) * phone.scale.x * (1 - z), phone.pos.y + r.y * phone.scale.y * (1 - z)}; t->place(); t->touch(); }
void tailor_scene(const std::string& s) {
  story_soon("", ""); land_scene(s);
  phone_find();
  for (const char* p : {"UI/All UI/UI/idle_ui/help_book/pages/page6.5", "All UI/UI/idle_ui/help_book/pages/page6.5"}) controls_page(at(p, true));
  for (TypeInfo* k : {&TI_story_scripter, &TI_play_back_controller}) for (Mono* o : monos_of(k)) if (const FieldMeta* f = find_field(o->mt, "dialogueBox")) if (Comp* t = (Comp*)raw(*(Obj**)((char*)W(o) + f->off))) { auto* q = (O_UnityEngine_UI_FontData*)((O_UnityEngine_UI_Text*)W(t))->f_m_FontData; Transform* r = t->go->tr; if (!q || q->f_m_BestFit || r->amin != r->amax) continue; // the lines of the stories: larger where the box has room, the original size at least
      q->f_m_BestFit = 1; q->f_m_MinSize = q->f_m_FontSize; q->f_m_MaxSize = q->f_m_FontSize * 13 / 10; r->size.y += 36; r->apos.y += (r->pivot.y * 36 - 16) * r->ls.y; r->place(); r->touch(); }
  if (s == "delivery") { // guide: buttons instead of the mouse and the wide space bar
    Transform* g = at("Canvas/replay_total/tutorial/page1"); move(kid(g, "Image"), 0, 0, 96, 104); move(kid(g, "Image (1)"), 0, 0, 96, 104); if (Transform* t = kid(g, "Image (2)")) { move(t, 0, 0, 96, 104); for (Transform* k : t->kids) move(k, -65, 0); } }
  if (s == "galaxy_battle") { // stick and D-pad instead of W, A, S, D
    Transform* c = at("Canvas/tutorial/control"); Transform* k = kid(c, "wasd"); for (const char* n : {"Image (1)", "Image (2)"}) if (Transform* t = kid(k, n)) set_active(t->go, false); move(kid(k, "Image"), 20, 32, 112, 120); move(kid(k, "Image (3)"), -20, 32, 112, 120); move(kid(kid(c, "shoot"), "Image"), 0, 0, 96, 104); }
  if (Transform* d = s == "home scene_ryunosuke" ? at("All UI/UI/dinner_sex/level1/control/wasd") : nullptr) for (Transform* k : d->kids) move(k, 0, 0, 80, 80); }

// ---- the settings row that chose the window size: speed of the pointer, 1 to 5
int pointer_speed() { return opt(O_SPEED); } static void set_speed(int v) { opt_set(O_SPEED, v); }
// A story is named a second before it opens, meanwhile the screen turns black. In that time its voices are read, a few in every picture, and its text is taken apart. All of it would fall into the picture that opens it otherwise
extern "C" Obj* UnityEngine_TextAsset_get_text(Obj* o);
static struct { std::string name; float since = 0; std::vector<std::pair<int, uint32_t>> voices; size_t next = 0; bool open = false; Obj *text = nullptr, *read = nullptr; } soon; // text: what was read, read: what became of it. Both are dropped when the story has opened
static Obj* take_apart(Obj* text) { Obj* r = gc_new(&TI_Ink_Runtime_SimpleJson_Reader); Ink_Runtime_SimpleJson_Reader_ctor(r, text); return Ink_Runtime_SimpleJson_Reader_ToDictionary(r); }
static void story_soon(const std::string& name, const std::string& voices) {
  static bool rooted; if (!rooted) { rooted = true; gc_root(&soon.text); gc_root(&soon.read); } soon.text = soon.read = nullptr; soon.voices.clear(); soon.next = 0; soon.open = !name.empty(); soon.name = name; soon.since = T_.time; if (!soon.open) return;
  std::vector<UObj*> v; res_all("audio/" + voices, class_ti(C_AudioClip), v, false); for (UObj* o : v) if (!o->loaded) soon.voices.push_back({o->id, o->born}); }
static void story_ahead() {
  if (!soon.open) return; const float t = T_.time - soon.since; const size_t left = soon.voices.size() - soon.next; if (t > 3) { story_soon("", ""); return; }
  if (left && t < .95f) { const size_t n = std::max<size_t>(4, (size_t)((float)left * T_.dt / std::max(T_.dt, .6f - t) + .99f)); for (size_t i = 0; i < n && soon.next < soon.voices.size(); i++) { const auto& q = soon.voices[soon.next++]; if (UObj* o = by_id(q.first)) if (!o->dead && o->born == q.second && !o->loaded) load_now(o); } load_pending(); return; }
  if (t < .62f || soon.read) return; guard("story ahead", [&] { if (!soon.text) { UObj* o = res_load("story_scripts/english/" + soon.name, &TI_UnityEngine_TextAsset); if (o) soon.text = UnityEngine_TextAsset_get_text(W(o)); else soon.open = false; } else soon.read = take_apart(soon.text); }); }
extern "C" Obj* Ink_Runtime_SimpleJson_TextToDictionary(Obj* text) { Str *a = (Str*)text, *b = (Str*)soon.text; if (soon.read && a && b && a->len == b->len && !memcmp(a->c, b->c, (size_t)a->len * 2)) { Obj* r = soon.read; story_soon("", ""); return r; } return take_apart(text); }
static std::string voices_of(const std::string& replay) { // as in play_back_controller.cs: whose voices a replay uses
  static const struct { const char *a, *b; } V[] = {{"replay_1_2", "story1_2"}, {"replay_3", "story3"}, {"replay_4", "story4"}, {"replay_6", "story6"}, {"replay_7", "story7"}, {"replay_8", "story8"}, {"replay_9", "story9"}, {"replay_10", "story10"}, {"replay_hs3_a", "hot_spring_story3"}, {"replay_hs3_b", "hot_spring_story3"}, {"replay_hs4", "hot_spring_story4"}, {"replay_hs5", "hot_spring_story5"}, {"replay_hs6_a", "hot_spring_story6"}, {"replay_hs6_b", "hot_spring_story6"}}; for (const auto& v : V) if (replay == v.a) return v.b; return ""; }
extern "C" { // a story begins (il2c/rules.txt): the screen is black for a second, enough to bring its first pictures
uint8_t story_named(Obj*, Obj* n) { if (n) { const std::string s = str_to_utf8(n); tex_place("story " + s); story_soon(s, s); } return 1; } uint8_t replay_named(Obj*, Obj* n) { if (n) { const std::string s = str_to_utf8(n), v = voices_of(s); tex_place("replay " + s); if (!v.empty()) story_soon(s, v); } return 1; } }
extern "C" {
void resolution_Update(Obj* o) { auto* r = (O_resolution*)o; int v = pointer_speed(); char b[8]; snprintf(b, sizeof b, "%d", v); UnityEngine_UI_Text_set_text(NN(r->f_res), str_utf8(b)); UnityEngine_UI_Selectable_set_interactable(NN(r->f_leftB), v > 1); UnityEngine_UI_Selectable_set_interactable(NN(r->f_rightB), v < 5); if (Comp* c = (Comp*)raw(r->f_changeB)) if (c->enabled) comp_enabled(c, false); } // "apply" has nothing to do any more
void resolution_left(Obj*) { set_speed(pointer_speed() - 1); } void resolution_right(Obj*) { set_speed(pointer_speed() + 1); } void resolution_change(Obj*) {} // "apply": the speed counts at once
}
