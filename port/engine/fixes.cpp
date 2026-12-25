// Faults of the original that players ran into, put right (il2c/rules.txt says where the game asks; true: the original goes on with it). The stories, their answers and the scenes themselves stay as they are.
// Others stand where they belong: loading and saving on the trip in app.cpp, the ride in ride.cpp, the chat in phone.cpp, corrected texts in tailor/texts.tsv.
#include "gfx.h"
#include "parts.h"
#include "app.h"
#include "home.h"
void col_size(GameObject* g, float k); // phys2d.cpp
#ifndef __vita__
bool as_it_was() { static bool b = getenv("FIXES_OFF"); return b; } // tests: the original's behaviour, for comparing
#else
bool as_it_was() { return false; }
#endif

// ---- the trip
// Every event of the trip waits for one day and one time. The rewind at the inn also forgets the first three (the one from home doesn't), and whoever then loaded a save was at home, with nobody there and no end in sight.
// So they stay remembered, what was missed comes on the next day at its time, and the last page is there again when a save from after it is loaded
static int coming; /* a story needs a few pictures until it is there */ static void event(O_TestSO* g, int flag, int photo, const char* story) { if (ListObj* p = (ListObj*)g->f_photos) if (p->size > 14 && photo < p->size) arr_data<int32_t>(p->items)[photo] = 1; arr_data<uint8_t>(((ListObj*)g->f_hs_stories)->items)[flag] = 1; coming = 600; LOG("[trip] what was missed: %d", flag); story_selecter_select_story(SF_story_selecter.f_instance, str_utf8(story)); }
extern "C" uint8_t trip_event(Obj* o) {
  O_TestSO* g = game_now(); ListObj* l = g ? (ListObj*)g->f_hs_stories : nullptr; if (!l || l->size < 8 || as_it_was()) return 1; uint8_t* had = arr_data<uint8_t>(l->items); const int day = g->f_days - g->f_prologue_hot_spring_day - 1, time = g->f_time; if (day >= 2) had[0] = had[1] = had[2] = 1; if (day < 10) return 1;
  static int place, late = -1; static bool page; if (place != g_sceneNo) { place = g_sceneNo; page = false; late = -1; coming = 0; } if (story_on()) { coming = 0; return 0; } if (coming > 0) { coming--; return 0; }
  if (day > 9 && time == 3 && !had[3]) { event(g, 3, 16, "hot_spring_story5"); return 0; } if (day > 10 && time == 3 && !had[4]) { late = g->f_days; event(g, 4, 17, "hot_spring_story6"); return 0; } if (day > 11 && time == 0 && had[5] && !had[6]) { event(g, 6, 18, "after_story1"); return 0; }
  GameObject* end = (GameObject*)raw(((O_ryoukan_story_trigger*)o)->f_end_of_version); if (!end) return 1; if (end->active) page = true; if (day == 11 && late == g->f_days) return 0; /* the page belongs to the day after that story */
  if (!page && had[4] && (had[6] || !had[5]) && (had[7] ? day > 11 || time : day > 11 && time)) { page = true; had[7] = 1; LOG("[trip] the last page"); set_active(end, true); return 0; } return 1; }

// ---- the chat: three and a half seconds for every message were most players' complaint about the phone. Now it is a little more than half of that, and a tap brings the next one at once (phone.cpp)
float wait_of(Mono* m, float s) { return m && m->mt == &TI_conversation_script && !as_it_was() ? s * .55f : s; }

// ---- the battle: on its easiest level the ones who come with a heart got their two scripts twice, so just these fell and fired twice as fast
static bool twin(Obj* o) { if (as_it_was()) return false; Comp* c = (Comp*)raw(o); if (!c || !c->go) return false; for (Comp* k : c->go->comps) { if (k == c) return false; if (k->cls == C_Mono && k->mt == c->mt && !k->dead) return true; } return false; } // the same one is there before it
// The shapes that can be hit followed every line of the drawings, wing tips and all. Now it is the ship's core that counts, and hearts are caught from a little further away
void battle_fair() { if (as_it_was()) return; auto size = [](Obj* o, float k) { if (UObj* u = o ? raw(o) : nullptr) if (u->cls == C_GameObject) col_size(L((GameObject*)u), k); }; if (Mono* m = script_of(&TI_game_manager_shooting_game)) { auto* g = (O_game_manager_shooting_game*)W(m); size(g->f_hearts, 1.8f); if (Arr* a = (Arr*)g->f_players) for (uint32_t i = 0; i < a->len; i++) size(arr_data<Obj*>(a)[i], .78f); } if (Mono* m = script_of(&TI_real_player_controlller)) col_size(m->go, .78f); }
extern "C" { uint8_t foe_moves(Obj* o) { return !twin(o); } uint8_t foe_shoots(Obj* o) { return !twin(o); } }
