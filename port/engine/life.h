// What this version adds to the days: weather, a garden and a cat on the balcony, tasks, trophies, the garage, the bank, the arcade, capsule toys, scratch cards, music, the morning report.
// Everything that belongs to one game is kept with more_set under its own name, so older saves stay usable and nothing of the game's own files is touched.
#pragma once
#include "skin.h"
#include "fx.h"
#include "audio.h"
typedef O_TestSO State; void play_sound(int blip, float pitch = 1, float vol = 1); // one of the sounds of audio.h, as loud as the effects are set
inline void opened(const char* what) { static double at = -9; if (page_front() && page_age() < .3f && ui_in.now - at > .4) { at = ui_in.now; void feat(const char*, int); feat(what, 1); } } // an app counts once each time it is opened
struct Nums { // some numbers that belong to a save, written one after the other under one name
  const char* key; int n; std::string was; std::vector<int> v; bool read = false; Nums(const char* key, int n) : key(key), n(n) {}
  std::vector<int>& get(); int& operator[](int i) { return get()[(size_t)i]; } void put(); bool empty() { return more_get(key).empty(); } };
uint32_t life_mix(uint32_t a, uint32_t b = 0, uint32_t c = 0); /* looks like chance, but is always the same for the same three */ uint32_t life_seed(); /* another one in every game */ inline float part(uint32_t h) { return (h >> 8) / 16777216.f; } int life_day(), life_time(); // time 0 to 3
void life_pay(int money, V2 from = {480, 300}); // the money changes before the next picture; coins fly from there
// ---- the apps in the phone (life.cpp holds the list)
struct LifeApp { const char *id, *label, *tile, *about; PageFn page; int (*news)(); }; enum { LIFE_APPS = 9 }; extern const LifeApp LIFE[LIFE_APPS]; int life_news(int i); bool life_open(const std::string& id); const char* life_about(const std::string& id);
Area app_screen(float in, Ink top, Ink low); void app_end(); Area app_page(float in); bool app_head(const std::string& name, Ink c, const std::string& right = "", bool coin = false); /* white, with the bar and the arrow of the game's own apps; app_head comes last */ extern V2 g_tile; // phone.cpp; screen: the app's own area, it grows out of its tile; home: true: back to the phone
void life_tick(); /* now and then, outside of the drawing */ void life_log(); void life_new_game();
// ---- what happens, for the tasks of the day and the trophies (life.cpp)
void trophy_wait(float seconds); /* a sign that is due doesn't come yet: something is about to be opened */ void feat(const char* what, int n = 1); int feat_today(const char* what); int64_t feat_all(const char* what); void feat_most(const char* what, int64_t n), feats_keep(); /* most: the best so far; keep: writes the totals to the card */ const char* trophy_info(); /* for the settings: whether the console takes them */ void trophies_look(); void trophy_draw(); Area trophy_area(); int trophies_got(int& of); void page_tasks(float), page_trophies(float), page_report(float); void report_open();
// ---- weather.cpp
enum { SKY_SUN, SKY_BREEZE, SKY_RAIN, SKY_STORM, SKY_FOG, SKIES }; int sky_at(int day, int time); int sky_now(); void sky_land(float a); void sky_around(); /* the street around the bar while its room is open */ void sky_behind(); int sky_guess(int day, int time, int& sure); const char* sky_name(int sky, bool night = false); void sky_icon(int sky, float x, float y, float size, float a, bool night = false); void sky_view(Area b, int sky, int time); /* the town under it */ void sky_draw(float a); /* over the street, the balcony and the ride, under the display */ void sky_sound(); int sky_bonus(); /* of a ride, in percent */ void page_weather(float);
// ---- balcony.cpp
void balcony_life(float a); /* small, on the railing of the game */ bool balcony_keys(uint32_t hit); void life_scene(float a); /* both: what the port adds to the scene itself */ void garden_tick(State* g); void cat_tick(State* g); void page_garden(float), page_cat(float); int garden_thirsty(), garden_free(), garden_ripe(); std::string garden_line(); bool cat_here(); bool balcony_bare(float x); /* nobody sits or leans there on the railing */ std::string cat_line(); void balcony_log();
// ---- money.cpp
enum { G_CARGO, G_DASH, G_TIME, G_MAGNET, G_BUMPER, G_LIGHTS, GARAGE }; int garage(int part); /* how far a part of the courier's gear has been improved; GARAGE: the ribbon's colours */ void page_garage(float), page_bank(float); int bank_news(); std::string bank_line(); void bank_tick(State* g); void money_log();
// ---- ride.cpp
int ride_extra(int base, std::string* why = nullptr); /* more for a ride through the bag and the weather */ int dash_price(); void ride_dash(), ride_life(float dt), ride_ribbon(float a), ride_done(int parcels, int metres, bool whole);
// ---- arcade.cpp, capsules.cpp, lucky.cpp
void page_arcade(float), page_capsule(float), page_lucky(float); int capsule_news(), lucky_news(); void capsule_token(int n, bool quiet = false); int figures_got(); void charm_draw(V2 at, float a, float push); /* the figure that hangs on the phone */ void arcade_log(), capsule_log(), lucky_log();
// ---- music.cpp
void page_music(float); void music_tick(); void music_log();
