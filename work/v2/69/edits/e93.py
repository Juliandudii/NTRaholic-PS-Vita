import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
T='engine/tailor.cpp'; F='engine/sfile.cpp'; X='il2c/exports.txt'; R='il2c/rules.txt'
# what lies in a folder of the resources, read or only listed
sub(F,'void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out) {','void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out, bool load) { // load: read them now, otherwise only which ones there are')
sub(F,'if (UObj* o = ggm->get(e.second)) { load_now(o); out.push_back(o); } } load_pending(); }','if (UObj* o = ggm->get(e.second)) { if (load) load_now(o); out.push_back(o); } } if (load) load_pending(); }')
sub('engine/loop.cpp','void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out);','void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out, bool load = true);')
# the translator: the reader of the stories' text files
s=open(P+R).read(); s=s.replace('ask play_back_selector::select_story = replay_named\n','ask play_back_selector::select_story = replay_named\n# a story\'s text is taken apart before the story opens, see story_ahead in engine/tailor.cpp\nnative Ink.Runtime.SimpleJson::TextToDictionary\n',1); assert 'TextToDictionary' in s; open(P+R,'w').write(s)
s=open(P+X).read(); a='method Ink.Runtime.Story::BindExternalFunctionGeneral\n'; assert s.count(a)==1; s=s.replace(a,a+'type Ink.Runtime.SimpleJson/Reader\nmethod Ink.Runtime.SimpleJson/Reader::.ctor\nmethod Ink.Runtime.SimpleJson/Reader::ToDictionary\n'); open(P+X,'w').write(s)
sub(T,'''extern "C" { // a story begins (il2c/rules.txt): the screen is black for a second, enough to bring its first pictures
uint8_t story_named(Obj*, Obj* n) { if (n) tex_place("story " + str_to_utf8(n)); return 1; } uint8_t replay_named(Obj*, Obj* n) { if (n) tex_place("replay " + str_to_utf8(n)); return 1; } }
''','''// A story is named a second before it opens, meanwhile the screen turns black. In that time its voices are read, a few in every picture, and its text is taken apart. All of it would fall into the picture that opens it otherwise
void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out, bool load); UObj* res_load(const std::string& path, TypeInfo* t); extern "C" Obj* UnityEngine_TextAsset_get_text(Obj* o);
static struct { std::string name; float since = 0; std::vector<std::pair<int, uint32_t>> voices; size_t next = 0; bool open = false; Obj *text = nullptr, *read = nullptr; } soon; // text: what was read, read: what became of it. Both are dropped when the story has opened
static Obj* take_apart(Obj* text) { Obj* r = gc_new(&TI_Ink_Runtime_SimpleJson_Reader); Ink_Runtime_SimpleJson_Reader__ctor(r, text); return Ink_Runtime_SimpleJson_Reader_ToDictionary(r); }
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
''')
s=open(P+T).read(); a=s.index('void tailor_frame(float dt) {'); print(s[a:a+400]); 
