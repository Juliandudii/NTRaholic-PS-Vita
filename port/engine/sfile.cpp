// Unity's serialized files, read in place: object tables, scripts' fields, Resources lookup.
#include "engine.h"
#include "sys.h"
#include "unlz4.h"
#include <atomic>
#include <map>
#include <list>
std::string g_data; SFile* g_cur; static std::vector<SFile*> files; static std::vector<UObj*> pend; static std::vector<Mono*> newSO; static std::vector<std::string> scenes, tags; static std::unordered_multimap<std::string, PP> container; static std::vector<std::pair<std::string, PP>> resList; static SFile* ggm;
static std::string lower(std::string s) { for (char& c : s) if (c >= 'A' && c <= 'Z') c += 32; return s; }
static std::string base_name(const std::string& s) { size_t p = s.find_last_of("/\\"); return p == std::string::npos ? s : s.substr(p + 1); }

// ---- objects.pack: the game's data files in LZ4 pieces of 16 KB each. A background thread brings all of it to memory; from then on nothing waits for the memory card. Without the pack the files are read as they are.
enum { PB = 14, PZ = 1 << PB, PN = 256 };
struct Packed { char name[48]; uint32_t size, first; }; struct PieceAt { uint32_t at, size; }; static DataFile opk, opkBg; static std::vector<Packed> packed; static std::vector<PieceAt> pieceAt; static uint8_t* opkMem; static std::atomic<uint32_t> opkHave{0};
bool objects_open(const std::string& file) { // false: no such file
  if (!opk.open(file)) return false; uint32_t h[4]; if (!opk.read(0, h, 16) || h[0] != 0x4f58544e || h[1] != 1) { LOG("%s is not usable (made by another version of the converter?)", file.c_str()); return false; } packed.resize(h[2]); pieceAt.resize(h[3]); if (!opk.read(16, packed.data(), packed.size() * sizeof(Packed)) || !opk.read((int64_t)(16 + packed.size() * sizeof(Packed)), pieceAt.data(), pieceAt.size() * sizeof(PieceAt))) { LOG("%s is cut short", file.c_str()); packed.clear(); return false; }
  opkMem = (uint8_t*)sys_block((size_t)opk.size); if (!opkMem) LOG("no memory for the objects, they stay on the card"); return opkBg.open(file); }
static void res_sort(); bool objects_packed() { return !packed.empty(); }
bool objects_ahead() { uint32_t at = opkHave.load(std::memory_order_relaxed); if (!opkMem || at >= opk.size) return false; uint32_t n = (uint32_t)std::min<int64_t>(256 << 10, opk.size - at); if (!opkBg.read(at, opkMem + at, n)) return false; opkHave.store(at + n, std::memory_order_release); return true; } // the next part; called by the background thread when it has nothing else to do
size_t g_diskBytes, g_diskReads, g_cardReads; // bytes and pieces unpacked; pieces that had to come from the card
static bool piece_to(SFile* f, uint32_t no, uint8_t* d, size_t n) {
  g_diskBytes += n; g_diskReads++; if (f->first < 0) { g_cardReads++; return f->fp->read((int64_t)no << PB, d, n); } const PieceAt& q = pieceAt[(size_t)f->first + no]; const uint8_t* s; if (opkMem && q.at + q.size <= opkHave.load(std::memory_order_acquire)) s = opkMem + q.at; else { static std::vector<uint8_t> t; t.resize(q.size); g_cardReads++; if (!opk.read(q.at, t.data(), q.size)) return false; s = t.data(); }
  if (q.size == n) { memcpy(d, s, n); return true; } return unlz4(s, q.size, d, n); }
// the pieces used last, unpacked, shared by all files
struct Piece { int fid = -1; uint32_t no = 0, use = 0; std::vector<uint8_t> d; }; static Piece piece[PN]; static uint32_t tick_; static std::unordered_map<uint64_t, int, Spread> where;
static const Piece& load_piece(SFile* f, uint32_t no) {
  uint64_t key = (uint64_t)f->fid << 32 | no; auto it = where.find(key); if (it != where.end()) { piece[it->second].use = ++tick_; return piece[it->second]; }
  int best = 0; for (int i = 1; i < PN; i++) if (piece[i].use < piece[best].use) best = i; Piece& p = piece[best]; if (p.fid >= 0) where.erase((uint64_t)p.fid << 32 | p.no);
  p.d.resize((size_t)std::max<int64_t>(0, std::min<int64_t>(PZ, f->size - ((int64_t)no << PB)))); if (!piece_to(f, no, p.d.data(), p.d.size())) LOG("cannot read %s", f->name.c_str()); p.fid = f->fid; p.no = no; p.use = ++tick_; where[key] = best; return p; }
static bool read_at(SFile* f, uint64_t at, uint8_t* d, size_t left, const char* what) {
  while (left) { uint32_t no = (uint32_t)(at >> PB), o = at & (PZ - 1); if (!o && left >= PZ) { if (!piece_to(f, no, d, PZ)) { LOG("cannot read %s", f->name.c_str()); return false; } d += PZ; at += PZ; left -= PZ; continue; } // whole pieces go straight to where they are wanted
    const Piece& p = load_piece(f, no); size_t n = std::min<size_t>(left, PZ - o); if (o + n > p.d.size()) { LOG("%s: %s past the end", f->name.c_str(), what); return false; } memcpy(d, p.d.data() + o, n); d += n; at += n; left -= n; } return true; }
const uint8_t* SFile::bytes(int i, std::vector<uint8_t>& tmp) { const Rec& r = recs[i]; tmp.resize(r.size + 8); read_at(this, base + r.off, tmp.data(), r.size, "an object"); return tmp.data(); }

static uint32_t be32(const uint8_t* p) { return p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3]; } static uint64_t be64(const uint8_t* p) { return (uint64_t)be32(p) << 32 | be32(p + 4); }
SFile* sfile(const std::string& nm) {
  std::string key = lower(base_name(nm)); for (SFile* f : files) if (f->name == key) return f->size ? f : nullptr;
  SFile* f = new SFile; f->name = key; f->fid = (int)files.size(); files.push_back(f); for (const Packed& p : packed) if (key == p.name) { f->first = (int)p.first; f->size = p.size; } if (f->first < 0) for (const char* dir : {"/", "/Resources/", "/resources/"}) { f->fp = new DataFile; if (f->fp->open(g_data + dir + base_name(nm))) { f->size = f->fp->size; break; } delete f->fp; f->fp = nullptr; } if (!f->size) { LOG("missing data file %s", nm.c_str()); return nullptr; }
  uint8_t h[48]; if (f->size < 48 || !read_at(f, 0, h, 48, "the start") || be32(h + 8) != 22 || h[16] != 0) { LOG("%s is not a file of the expected Unity version", nm.c_str()); f->size = 0; return nullptr; }
  uint32_t ms = be32(h + 20); f->base = be64(h + 32); std::vector<uint8_t> md(ms + 8); read_at(f, 48, md.data(), ms, "the table");
  Rd r(md.data(), ms); auto cstr = [&] { std::string s; while (uint8_t c = r.get<uint8_t>()) s += (char)c; return s; }; r.b -= 48 & 3; cstr(); r.get<int32_t>(); bool tree = r.get<uint8_t>(); if (tree) LOG("%s has type trees, not expected", nm.c_str());
  int nt = r.get<int32_t>(); for (int i = 0; i < nt; i++) { SFile::Type t{}; t.cls = r.get<int32_t>(); r.get<uint8_t>(); t.script = r.get<int16_t>(); if (t.cls == 114) r.p += 16; r.p += 16; f->types.push_back(t); }
  int no = r.get<int32_t>(); f->recs.resize(no); f->inst.assign(no, nullptr); for (int i = 0; i < no; i++) { r.al(); auto& o = f->recs[i]; o.pid = r.get<int64_t>(); o.off = (uint32_t)r.get<int64_t>(); o.size = r.get<uint32_t>(); o.type = (uint16_t)r.get<int32_t>(); }
  int ns = r.get<int32_t>(); for (int i = 0; i < ns; i++) { PP p; p.f = r.get<int32_t>(); r.al(); p.p = r.get<int64_t>(); f->scripts.push_back(p); }
  int ne = r.get<int32_t>(); for (int i = 0; i < ne; i++) { cstr(); r.p += 20; f->extn.push_back(cstr()); } f->ext.assign(ne, nullptr);
  if (!std::is_sorted(f->recs.begin(), f->recs.end(), [](auto& a, auto& b) { return a.pid < b.pid; })) std::sort(f->recs.begin(), f->recs.end(), [](auto& a, auto& b) { return a.pid < b.pid; }); if (r.bad) LOG("damaged table in %s", nm.c_str()); return f; }
int SFile::find(int64_t pid) const { if (recs.empty()) return -1; uint64_t g = (uint64_t)(pid - recs[0].pid); if (g < recs.size() && recs[(size_t)g].pid == pid) return (int)g; /* mostly numbered without gaps */ auto it = std::lower_bound(recs.begin(), recs.end(), pid, [](const Rec& r, int64_t p) { return r.pid < p; }); return it != recs.end() && it->pid == pid ? (int)(it - recs.begin()) : -1; }

// ---- which C# class a script object has
bool g_keepAll = false; // for the tools: also show the scripts the engine replaces
static const char* const skipScripts[] = {"CubismDrawable", "CubismRenderer", "CubismDisplayInfoParameterName", "CubismDisplayInfoPartName", "CubismPartsInspector", "CubismParametersInspector", "CubismMaskController", "CubismMaskTexture"};
TypeInfo* SFile::script_of(int i) {
  Type& t = types[recs[i].type]; if (t.looked) return t.drop ? nullptr : t.ti; t.looked = true; if (t.script < 0 || t.script >= (int)scripts.size()) return nullptr; PP p = scripts[t.script]; SFile* f = this; if (p.f) { SFile*& e = ext[p.f - 1]; if (!e) e = sfile(extn[p.f - 1]); f = e; } int k = f ? f->find(p.p) : -1; if (k < 0) return nullptr;
  std::vector<uint8_t> tmp; Rd r(f->bytes(k, tmp), f->recs[k].size); U_MonoScript s; rd(r, s); if (!g_keepAll) for (const char* n : skipScripts) if (s.m_ClassName == n) t.drop = true; t.part = s.m_ClassName == "CubismDrawable" ? 1 : s.m_ClassName == "CubismRenderer" ? 2 : 0; std::string as = s.m_AssemblyName; if (as.size() > 4 && as.compare(as.size() - 4, 4, ".dll") == 0) as.resize(as.size() - 4);
  t.ti = find_type(s.m_Namespace.c_str(), s.m_ClassName.c_str(), as.c_str()); if (!t.ti) t.ti = find_type(s.m_Namespace.c_str(), s.m_ClassName.c_str()); if (t.ti && (!(t.ti->flags & TF_UOBJ) || !(t.ti->flags & TF_ALLOC) || !t.ti->ctor)) t.ti = nullptr; if (t.ti) script_info(t.ti)->order = s.m_ExecutionOrder; else t.drop = true; return t.drop ? nullptr : t.ti; }

UObj* SFile::at(int i) {
  if (inst[i]) return inst[i]; int c = cls_of(i); UObj* o; TypeInfo* k = nullptr; if (c == C_Mono) { k = script_of(i); if (!k) return nullptr; o = new Mono; } else { o = make_native(c); if (!o) return nullptr; k = class_ti(c); }
  o->sf = this; o->pid = recs[i].pid; o->asset = true; o->loaded = false; inst[i] = o; adopt(o, c, k); if (c == C_Mono) { W(o); pend.push_back(o); } return o; }
UObj* SFile::get(PP p) { if (!p.p) return nullptr; SFile* f = this; if (p.f) { if (p.f < 0 || p.f > (int)ext.size()) return nullptr; SFile*& e = ext[p.f - 1]; if (!e) { e = sfile(extn[p.f - 1]); if (!e) return nullptr; } f = e; } int i = f->find(p.p); return i < 0 ? nullptr : f->at(i); }
void load_now(UObj* o) {
  if (o->loaded) return; o->loaded = true; SFile *f = o->sf, *old = g_cur; if (!f) return; int i = f->find(o->pid);
#ifndef __vita__ // tests: OBJECTS=1 tells what is read, to find what is read too late
  extern int g_frame; static const bool tell = getenv("OBJECTS"); if (tell) LOG("[object] %d %s %lld class %d, %d bytes", g_frame, f->name.c_str(), (long long)o->pid, o->cls, (int)f->recs[i].size);
#endif
  std::vector<uint8_t> tmp; Rd r(f->bytes(i, tmp), f->recs[i].size); g_cur = f; o->read(r); g_cur = old; if (r.bad || r.p > r.e) LOG("bad data: %s object %lld class %d", f->name.c_str(), (long long)o->pid, o->cls);
  static int depth; if (!depth) { depth++; load_pending(); depth--; } }
extern "C" void so_enable(Mono* m) { ScriptInfo* s = script_info(m->mt); if (m->awake) return; m->awake = true; if (s->m[M_Awake]) call0(nullptr, m->m, s->m[M_Awake]); if (s->m[M_OnEnable]) call0(nullptr, m->m, s->m[M_OnEnable]); }
void load_pending() { while (!pend.empty()) { UObj* o = pend.back(); pend.pop_back(); if (!o->loaded) { load_now(o); Mono* m = (Mono*)o; if (!m->go) newSO.push_back(m); } } while (!newSO.empty() && pend.empty()) { Mono* m = newSO.back(); newSO.pop_back(); so_enable(m); } }

// a model's parts are not created as objects; only the pictures they use are looked up
void read_parts(Transform* t, const std::vector<PP>& kids) {
  SFile* f = g_cur; auto d = std::make_shared<DrawParts>(); std::vector<uint8_t> a, b, c;
  for (const PP& k : kids) { int i = f->find(k.p); if (k.f || i < 0) continue; Rd r(f->bytes(i, a), f->recs[i].size); PP g; rd(r, g); int gi = f->find(g.p); if (gi < 0) continue; Rd q(f->bytes(gi, b), f->recs[gi].size); uint32_t n = q.count(12); std::vector<PP> cs(n); for (PP& x : cs) rd(q, x); d->layer = q.get<int32_t>(); int idx = -1; PP tex;
    for (PP& x : cs) { int ci = f->find(x.p); if (ci < 0 || f->cls_of(ci) != C_Mono) continue; f->script_of(ci); int part = f->types[f->recs[ci].type].part; if (!part) continue; Rd z(f->bytes(ci, c), f->recs[ci].size); z.p += 28; z.str(); if (part == 1) idx = z.get<int32_t>(); else { z.p += 20; rd(z, tex); } }
    if (idx >= 0 && tex.p) d->tex.push_back({idx, (Texture*)f->get(tex)}); }
  t->parts = d; }

// marks the records of those parts, so that a scene does not create objects for them
std::vector<uint8_t> parts_mask(SFile* f) {
  std::vector<uint8_t> m(f->recs.size()), a, b; for (size_t i = 0; i < f->recs.size(); i++) { if (f->cls_of((int)i) != C_Mono) continue; f->script_of((int)i); if (f->types[f->recs[i].type].part != 1) continue; Rd r(f->bytes((int)i, a), f->recs[i].size); PP g; rd(r, g); int gi = f->find(g.p); if (gi < 0) continue; m[gi] = 1; Rd q(f->bytes(gi, a), f->recs[gi].size); uint32_t n = q.count(12);
    for (uint32_t k = 0; k < n; k++) { PP c; rd(q, c); int ci = f->find(c.p); if (ci < 0) continue; m[ci] = 1; if (f->cls_of(ci) == C_MeshFilter) { Rd z(f->bytes(ci, b), f->recs[ci].size); PP x; rd(z, x); rd(z, x); int mi = x.f ? -1 : f->find(x.p); if (mi >= 0) m[mi] = 1; } } }
  return m; }

// ---- script fields
static const uint8_t KS[] = {1, 1, 2, 2, 4, 4, 8, 8, 4, 8}; static uint32_t ksize(int k) { switch (k) { case FK_F2: return 8; case FK_F3: return 12; case FK_F4: return 16; case FK_F6: return 24; case FK_F16: return 64; } return k <= FK_R8 ? KS[k] : 0; }
struct NatPtr : Obj { void* p; }; // AnimationCurve, Gradient, RectOffset: one native pointer first
#include "parts.h"
static Obj* new_obj(TypeInfo* k) { Obj* o = gc_new(k); if (k->ctor) { CC(*k); k->ctor(o); } return o; }
static void read_one(Rd& r, uint8_t* p, int kind, TypeInfo* t, SFile* sf, bool field) {
  switch (kind) {
    case FK_STR: { uint32_t n = r.count(); *(Obj**)p = str_utf8((const char*)r.p, (int)n); r.p += n; r.al(); break; }
    case FK_PPTR: { PP q; rd(r, q); UObj* o = sf->get(q); if (o && o->mt != t && !is_a(o->mt, t)) o = nullptr; *(Obj**)p = W(o); break; }
    case FK_CLASS: { Obj* o = *(Obj**)p; if (!o || !field) *(Obj**)p = o = new_obj(t); read_fields(r, (uint8_t*)o, t, sf); if (ScriptInfo* s = script_info(t); s->m[M_AfterDeserialize]) call0(nullptr, o, s->m[M_AfterDeserialize]); break; }
    case FK_STRUCT: read_fields(r, p, t, sf); break;
    case FK_CURVE: { NatPtr* o = (NatPtr*)gc_new(t); o->p = curve_read(r); *(Obj**)p = o; break; }
    case FK_GRAD: { NatPtr* o = (NatPtr*)gc_new(t); o->p = malloc(168); if (r.has(168)) { memcpy(o->p, r.p, 168); r.p += 168; } *(Obj**)p = o; break; }
    case FK_ROFF: { NatPtr* o = (NatPtr*)gc_new(t); o->p = malloc(16); if (r.has(16)) { memcpy(o->p, r.p, 16); r.p += 16; } *(Obj**)p = o; break; }
    default: { uint32_t n = ksize(kind); if (!n) { LOG("field kind %d not readable", kind); r.bad = true; r.p = r.e; return; } if (r.has(n)) { memcpy(p, r.p, n); r.p += n; } if (n < 4 && field) r.al(); } } }
void read_fields(Rd& r, uint8_t* base, TypeInfo* k, SFile* sf) {
  for (int i = 0; i < k->nfields && !r.bad; i++) { const FieldMeta& f = k->fields[i]; uint8_t* p = base + f.off;
    if (f.kind != FK_ARR && f.kind != FK_LIST) { read_one(r, p, f.kind, f.type, sf, true); continue; }
    uint32_t n = r.count(); TypeInfo* at = f.kind == FK_ARR ? f.type : arr_type(f.etype); Obj* a = new_arr_(at, n); if (f.kind == FK_ARR) *(Obj**)p = a; else { ListObj* l = (ListObj*)new_obj(f.type); l->items = a; l->size = (int32_t)n; *(Obj**)p = l; }
    uint32_t es = ksize(f.ekind); if (es) { if (r.has((size_t)n * es)) { memcpy(((Arr*)a)->data, r.p, (size_t)n * es); r.p += (size_t)n * es; } } else for (uint32_t j = 0; j < n && !r.bad; j++) read_one(r, ((Arr*)a)->data + (size_t)j * at->size, f.ekind, f.etype, sf, false); r.al(); } }
static void copy_one(uint8_t* d, const uint8_t* s, int kind, TypeInfo* t) {
  switch (kind) { case FK_STR: *(Obj**)d = *(Obj**)s; break; case FK_PPTR: { Obj* m = *(Obj**)s; UObj* o = raw(m); *(Obj**)d = o && o->twin ? W(o->twin) : m; break; }
    case FK_CLASS: { Obj* o = *(Obj**)s; if (!o) { *(Obj**)d = nullptr; break; } Obj* c = *(Obj**)d; if (!c || c == o || c->klass != o->klass) *(Obj**)d = c = new_obj(o->klass); copy_fields((uint8_t*)c, (uint8_t*)o, o->klass); if (ScriptInfo* q = script_info(o->klass); q->m[M_AfterDeserialize]) call0(nullptr, c, q->m[M_AfterDeserialize]); break; }
    case FK_STRUCT: copy_fields(d, s, t); break; case FK_CURVE: case FK_GRAD: case FK_ROFF: { NatPtr* o = *(NatPtr**)s; if (!o) { *(Obj**)d = nullptr; break; } NatPtr* c = (NatPtr*)gc_new(o->klass); int n = kind == FK_GRAD ? 168 : 16; if (kind == FK_CURVE) c->p = curve_copy(o->p); else { c->p = malloc(n); memcpy(c->p, o->p, n); } *(Obj**)d = c; break; }
    default: memcpy(d, s, ksize(kind)); } }
void copy_fields(uint8_t* d, const uint8_t* s, TypeInfo* k) {
  for (int i = 0; i < k->nfields; i++) { const FieldMeta& f = k->fields[i]; if (f.kind != FK_ARR && f.kind != FK_LIST) { copy_one(d + f.off, s + f.off, f.kind, f.type); continue; }
    Obj* so = *(Obj**)(s + f.off); if (!so) { *(Obj**)(d + f.off) = nullptr; continue; } Obj* sa = f.kind == FK_ARR ? so : ((ListObj*)so)->items; uint32_t n = f.kind == FK_ARR ? ((Arr*)so)->len : ((ListObj*)so)->size; TypeInfo* at = f.kind == FK_ARR ? so->klass : arr_type(f.etype); Obj* a = new_arr_(at, n); if (f.kind == FK_ARR) *(Obj**)(d + f.off) = a; else { ListObj* l = (ListObj*)new_obj(f.type); l->items = a; l->size = (int32_t)n; *(Obj**)(d + f.off) = l; }
    uint32_t es = ksize(f.ekind); uint8_t *q = ((Arr*)a)->data; const uint8_t* z = sa ? ((Arr*)sa)->data : nullptr; if (es) { if (n) memcpy(q, z, (size_t)n * es); } else for (uint32_t j = 0; j < n; j++) copy_one(q + (size_t)j * at->size, z + (size_t)j * at->size, f.ekind, f.etype); } }
// Every picture and text of the interface has an event of its own that tells when it is cut off, eight objects each. In this game nobody listens to them, but they were a third of everything a collection has to look at: the empty ones share a single event
void share_event(Obj* o, TypeInfo* k) {
  if (k != &TI_UnityEngine_UI_Image && k != &TI_UnityEngine_UI_Text && k != &TI_UnityEngine_UI_RawImage && k != &TI_TMPro_TextMeshProUGUI) return; static Obj* none; Obj*& e = ((O_UnityEngine_UI_MaskableGraphic*)o)->f_m_OnCullStateChanged; if (!e || e == none) return;
  auto* g = (O_UnityEngine_Events_PersistentCallGroup*)((O_UnityEngine_Events_UnityEventBase*)e)->f_m_PersistentCalls; if (!g || !g->f_m_Calls || ((ListObj*)g->f_m_Calls)->size) return; if (!none) { none = e; gc_root(&none); } e = none; }
void Mono::read(Rd& r) { PP g; rd(r, g); enabled = r.get<uint8_t>(); r.al(); PP s; rd(r, s); aname = r.str(); go = (GameObject*)g_cur->get(g); if (go) aname.clear(); SFile* f = g_cur; Obj* o = W(this); read_fields(r, (uint8_t*)o, mt, f); share_event(o, mt); if (r.p != r.e && !r.bad) LOG("%s: %d bytes left over in %s %lld", type_full_name(mt).c_str(), (int)(r.e - r.p), f->name.c_str(), (long long)pid); if (ScriptInfo* q = script_info(mt); q->m[M_AfterDeserialize]) call0(nullptr, o, q->m[M_AfterDeserialize]); }

// ---- project settings and Resources
static const char* const builtinTags[] = {"Untagged", "Respawn", "Finish", "EditorOnly", "", "MainCamera", "Player", "GameController"};
const std::string& tag_name(int t) { static std::string b[8]; if (t < 8) { b[t] = builtinTags[t]; return b[t]; } return t - 20000 < (int)tags.size() && t >= 20000 ? tags[t - 20000] : (b[0] = "Untagged", b[0]); }
int tag_id(const std::string& s) { for (int i = 0; i < 8; i++) if (s == builtinTags[i]) return i; for (size_t i = 0; i < tags.size(); i++) if (tags[i] == s) return 20000 + (int)i; return -1; }
const std::vector<std::string>& build_scenes() { return scenes; }
void data_open(const std::string& dir) {
  g_data = dir; objects_open(dir + "/objects.pack"); ggm = sfile("globalgamemanagers"); if (!ggm) return; std::vector<uint8_t> tmp;
  for (size_t i = 0; i < ggm->recs.size(); i++) { int c = ggm->cls_of((int)i); if (c != 141 && c != 78 && c != 147) continue; Rd r(ggm->bytes((int)i, tmp), ggm->recs[i].size);
    if (c == 141) { U_BuildSettings b; rd(r, b); for (auto& s : b.scenes) { std::string n = base_name(s); scenes.push_back(n.substr(0, n.rfind('.'))); } } else if (c == 78) { U_TagManager t; rd(r, t); tags = t.tags; } else { U_ResourceManager m; rd(r, m); for (auto& e : m.m_Container) { container.emplace(e.first, e.second); resList.push_back({e.first, e.second}); } } } res_sort(); }
TypeInfo* script_type(SFile* f, PP p) { // class behind a reference to a MonoScript
  if (!f || !p.p) return nullptr; if (p.f) { if (p.f < 0 || p.f > (int)f->ext.size()) return nullptr; SFile*& e = f->ext[p.f - 1]; if (!e) e = sfile(f->extn[p.f - 1]); f = e; } if (!f) return nullptr; static std::map<std::pair<SFile*, int64_t>, TypeInfo*> known; auto k = std::make_pair(f, p.p); auto it = known.find(k); if (it != known.end()) return it->second; TypeInfo* t = nullptr; int i = f->find(p.p); if (i >= 0) { std::vector<uint8_t> tmp; Rd r(f->bytes(i, tmp), f->recs[i].size); U_MonoScript s; rd(r, s); t = find_type(s.m_Namespace.c_str(), s.m_ClassName.c_str()); } return known[k] = t; }
static TypeInfo* pp_type(PP p) { SFile* f = ggm; if (p.f) { SFile*& e = ggm->ext[p.f - 1]; if (!e) e = sfile(ggm->extn[p.f - 1]); f = e; } if (!f) return nullptr; int i = f->find(p.p); if (i < 0) return nullptr; int c = f->cls_of(i); return c == C_Mono ? f->script_of(i) : class_ti(c); }
bool type_assignable(TypeInfo* from, TypeInfo* to);
static std::string res_path(const std::string& s) { std::string p = lower(s); while (!p.empty() && p.back() == '/') p.pop_back(); return p; }
UObj* res_load(const std::string& path, TypeInfo* t) { auto r = container.equal_range(res_path(path)); UObj* best = nullptr; for (auto it = r.first; it != r.second; ++it) { TypeInfo* k = pp_type(it->second); if (k && type_assignable(k, t)) { UObj* o = ggm->get(it->second); if (!best) best = o; if (o && o->cls == C_Texture2D) return o; } } if (best) { load_now(best); load_pending(); } return best; }
static std::vector<uint32_t> resBy; static void res_sort() { for (uint32_t i = 0; i < resList.size(); i++) resBy.push_back(i); auto less = [](uint32_t a, uint32_t b) { return resList[a].first < resList[b].first; }; if (!std::is_sorted(resBy.begin(), resBy.end(), less)) std::stable_sort(resBy.begin(), resBy.end(), less); } // the folders of the resources, by path
void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out, bool load) { // load: read them now, otherwise only which ones there are
  const std::vector<uint32_t>& by = resBy; std::string p = res_path(path), q = p.empty() ? p : p + "/"; std::vector<uint32_t> hit; for (const std::string& s : {p, q}) for (auto i = std::lower_bound(by.begin(), by.end(), s, [](uint32_t a, const std::string& b) { return resList[a].first < b; }); i != by.end() && resList[*i].first.compare(0, s.size(), s) == 0; ++i) if (resList[*i].first == p || resList[*i].first.compare(0, q.size(), q) == 0) hit.push_back(*i); else break;
  std::sort(hit.begin(), hit.end()); hit.erase(std::unique(hit.begin(), hit.end()), hit.end()); for (uint32_t i : hit) { auto& e = resList[i]; TypeInfo* k = pp_type(e.second); if (k && type_assignable(k, t)) if (UObj* o = ggm->get(e.second)) { if (load) load_now(o); out.push_back(o); } } if (load) load_pending(); }
