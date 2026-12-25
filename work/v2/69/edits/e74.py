# e74: saving and loading at the inn; the automatic save of the day before is really that of the day before; what must not outlive a game is forgotten; music after coming home from the inn
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
A='engine/app.cpp'; H='engine/app.h'
sub(H,'bool in_menu(); bool in_home();','bool in_menu(); bool in_home(); bool at_inn();')
sub(H,'int stories = 0, photos = 0, allPhotos = 0, best = 0, energy = 0, maxEnergy = 0; };','int stories = 0, photos = 0, allPhotos = 0, best = 0, energy = 0, maxEnergy = 0; bool inn = false; /* made on the trip */ };')
sub(A,'bool in_home() { return scene_name() == build_scenes()[2]; }','bool in_home() { return scene_name() == build_scenes()[2]; } bool at_inn() { return scene_name() == build_scenes()[7]; }')
sub(A,'more["played"] = std::to_string(playedHere); std::string t;','more["played"] = std::to_string(playedHere); more["inn"] = at_inn() ? "1" : ""; std::string t;')
sub(A,'extern "C" { uint8_t more_load(Obj*, int32_t) { moreNext = true; return 1; } uint8_t more_reset(Obj*) { more.clear(); return 1; } }','static void told_nothing() { SF_notice_check = {}; } /* which notices this game has shown: the original keeps that until it is switched off, so a second game went without some of them */ extern "C" { uint8_t more_load(Obj*, int32_t) { moreNext = true; told_nothing(); return 1; } uint8_t more_reset(Obj*) { more.clear(); told_nothing(); return 1; } }')
sub(A,'s.when = more_num("when"); s.played = more_num("played");','s.when = more_num("when"); s.played = more_num("played"); s.inn = more_num("inn") == 1;')
# where one can save
sub(A,'bool can_save(std::string* why) { // like the phone of the original: at home, while nothing is going on\n','''static bool inn_free() { // in his room at the inn: nobody talks, nothing is acted out, nobody sleeps or turns back the days
  bool ok = false; guard("free", [&] { auto* r = (O_ryoukan_manager*)SF_ryoukan_manager.f_instance; if (!r || !raw((Obj*)r) || ryoukan_manager_storying((Obj*)r) || str_to_utf8(ryoukan_manager_where_ryunosuke((Obj*)r)) != "room") return; if (r->f_black && ((O_UnityEngine_UI_Graphic*)r->f_black)->f_m_Color.w > .02f) return; Transform *t = game_at("timeline"), *u = game_at("All UI/UI/idle_ui"); if (!u || !seen(u)) return; if (t) for (Transform* k : t->kids) if (seen(k)) return; for (const char* w : {"end_of_version", "time_back_confirm"}) if (seen(kid_of(u, w))) return; ok = true; }); return ok && !story_on(); }
bool can_save(std::string* why) { // like the phone of the original at home, while nothing is going on; and, other than there, on the trip as well
''')
sub(A,'if (!in_home()) return no("Saving works at home."); if (covered()) return no("Just a moment.");','if (!in_home() && !at_inn()) return no("Saving works at home."); if (covered()) return no("Just a moment."); if (at_inn()) return inn_free() ? true : no("Saving works in your own room, when nothing else is going on.");')
# the picture may come later
sub(A,'static void slot_write(int n, const std::string& game, const std::string& side, bool undo) {','static void slot_write(int n, const std::string& game, const std::string& side, bool undo, bool picture = true) {')
sub(A,'slot_read(n, undo); due.push_back({n, h}); snap_fetch(true); }','slot_read(n, undo); if (!picture) return; due.push_back({n, h}); snap_fetch(true); }')
sub(A,'static void slot_auto() { static int day = -1;','static bool dayNew; static void slot_auto(bool picture = true) { static int day = -1;')
sub(A,'next ? side_file(SLOT_BEFORE) : "", g_slots[0].undo); }\n','''next ? side_file(SLOT_BEFORE) : "", g_slots[0].undo, picture); }
extern "C" uint8_t day_saved(Obj*) { // the game itself saves at the beginning of every day, in the dark. That has to go the same way: otherwise the new day is already in the slot when the port wants to put the old one aside. The picture is made as soon as there is something to see
  if (!g_ownUi || in_menu()) return 1; slot_auto(false); dayNew = true; return 0; }
''')
sub(A,'if (can_save()) { slot_auto(); autoSum = state_sum(); toast("", I_SAVE, 1.6f); } snap_drop(); } return; } if (!opt(O_KEEP) || !in_home() || page_any()','if (can_save()) { slot_auto(); dayNew = false; autoSum = state_sum(); toast("", I_SAVE, 1.6f); } snap_drop(); } return; } if ((!opt(O_KEEP) && !dayNew) || !(in_home() || at_inn()) || page_any()')
sub(A,'bool safe = opt(O_KEEP) && in_home() && autoSum','const bool here = in_home() || at_inn(), safe = opt(O_KEEP) && here && autoSum')
sub(A,'safe ? " Your game is saved." : in_home() ? " Save soon."','safe ? " Your game is saved." : here ? " Save soon."')
# into the game
sub(A,'static void go_home(int n) { slots_later(true); page_close_all(); if (in_menu()) { guard("load", [&] { if (n >= 0) scene_manager_load(game_man(), n); }); start_scene(); return; }\n','''static bool on_trip() { // this save belongs to the inn: it was made there, or by an earlier version while the trip lasted. At home it would go straight into a wrong ending, or nowhere
  O_TestSO* g = game_now(); if (!g || !g->f_prologue_hot_spring_day) return false; if (more_get("inn") == "1") return true; bool begun = false; for (int i = 0; i < 5; i++) begun |= list_bool(g->f_hs_stories, i); return begun && !list_bool(g->f_hs_stories, 6); }
static void to_inn() { T_.scale = 1; audio_silence(); scene_request(7); }
static void trip_waits() { // the original offers the departure on one single day. Who has missed it, or was brought home from the trip by loading, can leave now
  O_TestSO* g = game_now(); if (!g || g->f_progress < 15 || !g->f_prologue_hot_spring_day || g->f_days <= g->f_prologue_hot_spring_day + 1) return; for (int i = 0; i < 8; i++) if (list_bool(g->f_hs_stories, i)) return; g->f_prologue_hot_spring_day = g->f_days - 1; }
static bool musicDue; static void go_home(int n) { slots_later(true); page_close_all(); if (in_menu()) { guard("load", [&] { if (n >= 0) scene_manager_load(game_man(), n); }); if (n >= 0 && on_trip()) cover(to_inn); else start_scene(); return; }
''')
sub(A,'guard("load", [&] { scene_manager_load(game_man(), n); }); if (here) guard("load"','guard("load", [&] { scene_manager_load(game_man(), n); }); if (on_trip()) { to_inn(); return; } trip_waits(); if (here) guard("load"')
sub(A,'else { T_.scale = 1; music_on(); scene_request(2); } }); }','else { T_.scale = 1; music_on(); musicDue = true; /* the inn silences everything when one leaves it */ scene_request(2); } }); }')
sub(A,'pages.clear(); asks.clear(); autoSum = 0; if (scene == build_scenes()[0])','pages.clear(); asks.clear(); autoSum = 0; SF_passenger_script.f__canInteract = 1; /* whoever left the street right after a tap on somebody could never talk to anybody again */ if (in_home()) { trip_waits(); if (musicDue) music_on(); } musicDue = false; if (scene == build_scenes()[0])')
sub('engine/fixes.cpp','uint8_t day_saved(Obj*) { return 1; }\n','')
P='engine/pages.cpp'
sub(P,'a = "Saved " + a; if (s.played >= 60)','a = (s.inn ? "At the inn, saved " : "Saved ") + a; if (s.played >= 60)')
sub(P,'"Automatic save", "At home, whenever something has changed."','"Automatic save", "At home and at the inn, whenever something has changed."')
Q='engine/apps.cpp'
sub(Q,'whenever you are at home. The game also saves by itself there, and keeps the day before.", "On the trip you can\'t save. So use a slot of its own before you leave."','whenever you are at home. The game also saves by itself there, and keeps the day before.", "On the trip you can save in your own room. Still, keep a slot from before you leave."')
sub(Q,'"It comes by itself. The day after, a trip begins: save before you leave, there is no saving on the way."','"It comes by itself. The day after, a trip begins: keep a save from before you leave."')
sub(Q,'"It is on the day after the news. Save first, because there is no saving on the trip."','"It is on the day after the news. Keep a save from before the trip."')
