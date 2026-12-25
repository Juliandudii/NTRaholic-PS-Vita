R='/home/user/ntraholic-vita-port/port/'
def edit(f, pairs):
    s=open(R+f).read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:110]); s=s.replace(a,b)
    open(R+f,'w').write(s)
edit('engine/disk.cpp',[
 ('// A file is either completely the new one or completely the old one, whenever the power goes off: the new content goes into <name>.tmp and is read back from the card, only then the names change,\n// first the old file\'s to <name>.old, then the new one\'s. Every file ends with its length and a checksum. What an interrupted change of the names left behind is put in order before a file is used for the first time.\n',
  '// A file is either completely the new one or completely the old one, whenever the power goes off: the new content goes into <name>.tmp and is read back from the card, only then the names change,\n// first the old file\'s (to <name>.old or what disk_keep says), then the new one\'s. Every file ends with the name its forerunner gets, its length and a checksum. What an interrupted change of names left behind is put in order before a file is used for the first time.\n'),
 ('namespace { struct Tail { char magic[8]; uint32_t size, sum, pad; }; }','namespace { struct Tail { char magic[8]; uint32_t size, sum, keep; }; } // size: of everything before it, sum: over that, keep: how long the forerunner\'s name is, which stands right before\n'),
 ('enum { NOTHING, WHOLE, PLAIN, BROKEN }; static int whole(const std::string& p, std::string& o) {','enum { NOTHING, WHOLE, PLAIN, BROKEN }; static int whole(const std::string& p, std::string& o, std::string* keep = nullptr) {'),
 ('return o.size() == e.size && sum(o.data(), o.size()) == e.sum ? WHOLE : BROKEN; }','if (o.size() != e.size || sum(o.data(), o.size()) != e.sum || e.keep > e.size) return BROKEN; if (keep) *keep = o.substr(o.size() - e.keep); o.resize(o.size() - e.keep); return WHOLE; }'),
 ('Lock l(om); if (!seen.insert(p).second) return; const std::string t = p + ".tmp"; if (!there(t)) return; std::string o; int k = whole(t, o); if (k == WHOLE || (k == PLAIN && !there(p))) { if (there(p)) rename_to(p, p + ".old"); rename_to(t, p); LOG("%s: finished what was interrupted", p.c_str()); } else drop(t); }',
  'Lock l(om); if (!seen.insert(p).second) return; const std::string t = p + ".tmp", x = p + ".x", b = p + ".before"; if (there(x)) { if (!there(p)) rename_to(x, p); else if (!there(b)) rename_to(x, b); else drop(x); } // two files were changing places\n  if (!there(t)) return; std::string o, keep; int k = whole(t, o, &keep); if (k == WHOLE || (k == PLAIN && !there(p))) { if (there(p)) { if (keep.empty()) drop(p); else rename_to(p, p.substr(0, p.rfind(\'/\') + 1) + keep); } rename_to(t, p); LOG("%s: finished what was interrupted", p.c_str()); } else drop(t); }'),
 ('if (whole(p + ".old", o) == WHOLE || whole(p + ".before", o) == WHOLE) { repaired.push_back(p); return true; } return false; }','if (whole(p + ".old", o) == WHOLE || whole(p + ".before", o) == WHOLE) { Lock l(mx); repaired.push_back(p); return true; } return false; }'),
 ('Tail e{}; memcpy(e.magic, MAGIC, 8); e.size = (uint32_t)d.size(); e.sum = sum(d.data(), d.size()); step(); FILE* f = fopen(t.c_str(), "wb"); if (!f) { LOG("cannot write %s", t.c_str()); return false; }\n  step(f, &d); bool ok = fwrite(d.data(), 1, d.size(), f) == d.size() && fwrite(&e, 1, sizeof e, f) == sizeof e && fflush(f) == 0;',
  'const std::string name = keep.substr(keep.rfind(\'/\') + 1), all = d + name; Tail e{}; memcpy(e.magic, MAGIC, 8); e.size = (uint32_t)all.size(); e.sum = sum(all.data(), all.size()); e.keep = (uint32_t)name.size(); step(); FILE* f = fopen(t.c_str(), "wb"); if (!f) { LOG("cannot write %s", t.c_str()); return false; }\n  step(f, &all); bool ok = fwrite(all.data(), 1, all.size(), f) == all.size() && fwrite(&e, 1, sizeof e, f) == sizeof e && fflush(f) == 0;'),
 ('if (there(p) && (bad || !rename_to(p, keep))) drop(p); if (rename_to(t, p)) { card_rest(); return true; } if (there(keep) && !there(p)) rename_to(keep, p); return false; }','if (there(p) && (bad || keep.empty() || !rename_to(p, keep))) drop(p); if (rename_to(t, p)) { card_rest(); return true; } if (!keep.empty() && !there(p) && there(keep)) rename_to(keep, p); return false; }'),
 ('View v = view(p); if (v.k != NONE) views[k]','View v = view(p); if (v.k != NONE && !k.empty()) views[k]'),
 ('if (i != views.end() && (p == a.b || i->second.d == a.d)) views.erase(i);','if (i != views.end() && (p == a.b || i->second.d == a.d)) views.erase(i); /* nothing has changed */'),
 ('if (whole(p + e, o) == WHOLE) { Lock l(mx); repaired.push_back(p); return true; } return false; }','{ int k = whole(p + e, o); if (k == WHOLE || k == PLAIN) { Lock l(mx); repaired.push_back(p); return true; } } return false; }'),
])
edit('engine/disk.h',[
 ('/* the next write of this file leaves what it held before under this name instead */','/* the next write of this file leaves what it held before under this name instead, in the same folder; no name: nowhere */'),
])
edit('runtime/rtapi.h',[
 ('extern std::string g_saveMore, g_loadMore; /* what the port keeps in a save besides the game\'s own state (bcl.cpp) */','extern std::string (*g_saveMore)(); extern void (*g_loadMore)(const std::string&); /* what the port keeps in a save besides the game\'s own state (bcl.cpp) */'),
])
edit('runtime/bcl.cpp',[
 ('std::string g_saveMore, g_loadMore; static const uint8_t MORE','std::string (*g_saveMore)(); void (*g_loadMore)(const std::string&); static const uint8_t MORE'),
 ('save_manager_ctor(s, cs); if (!save_obj(s, slot(n), &g_saveMore)) LOG','save_manager_ctor(s, cs); std::string more; if (g_saveMore) more = g_saveMore(); if (!save_obj(s, slot(n), g_saveMore ? &more : nullptr)) LOG'),
 ('Obj* save_system_Load(int32_t n) { return load_obj(&TI_save_manager, slot(n), &g_loadMore); }','Obj* save_system_Load(int32_t n) { std::string more; Obj* s = load_obj(&TI_save_manager, slot(n), &more); if (g_loadMore) g_loadMore(more); return s; }'),
])
edit('il2c/rules.txt',[
 ('ask story_selecter::select_story = story_named','# what the port keeps in a save besides the game\'s state follows the game: loaded and forgotten together with it (engine/app.cpp)\nask CharacterStats::load = more_load\nask CharacterStats::reset = more_reset\nask story_selecter::select_story = story_named'),
])
edit('engine/app.cpp',[
 ('static bool smallOk[SLOTS]; static void slot_read(int n) {',
  '// the port\'s own things in a save, short texts by name: when it was made, the time played, shares, hints ...\ntypedef std::map<std::string, std::string> More; static More more, moreRead; static bool moreNext; static More more_from(const std::string& t) { More m; for (size_t i = 0; i < t.size();) { size_t e = t.find(\'\\n\', i); if (e == std::string::npos) e = t.size(); size_t s = t.find(\' \', i); if (s != std::string::npos && s < e) m[t.substr(i, s - i)] = t.substr(s + 1, e - s - 1); i = e + 1; } return m; }\nstatic std::string more_text() { more["when"] = std::to_string(clock_now()); more["played"] = std::to_string(playedHere); std::string t; for (auto& e : more) if (!e.second.empty()) t += e.first + " " + e.second + "\\n"; return t; } std::string more_get(const char* k, const std::string& def) { auto i = more.find(k); return i == more.end() ? def : i->second; } void more_set(const char* k, const std::string& v) { more[k] = v; }\nstatic void more_seen(const std::string& t) { moreRead = more_from(t); if (moreNext) { moreNext = false; more = moreRead; } } static const bool moreOn = (g_saveMore = more_text, g_loadMore = more_seen, true); extern "C" { uint8_t more_load(Obj*, int32_t) { moreNext = true; return 1; } uint8_t more_reset(Obj*) { more.clear(); return 1; } }\nstatic int64_t more_num(const char* k) { auto i = moreRead.find(k); return i == moreRead.end() ? 0 : atoll(i->second.c_str()); }\nstatic bool smallOk[SLOTS]; static void slot_read(int n) {'),
 ('if (!m) return; s.used = true; s.day = m->f_days;','if (!m) return; s.used = true; s.when = more_num("when"); s.played = more_num("played"); s.day = m->f_days;'),
 ('if (memcmp(h.magic, "NTSP", 4) || h.version != 1 || h.day != s.day || h.money != s.money) return; s.when = h.when; s.played = h.played;','if (memcmp(h.magic, "NTSP", 4) || h.version != 1 || h.day != s.day || h.money != s.money || (s.when && h.when != s.when)) return; s.when = h.when; s.played = h.played;'),
 ('g_slots[n].played = h.played; } }\n','g_slots[n].played = h.played; } }\n'),
])
