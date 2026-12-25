// The game's own interface objects, as home.cpp and phone.cpp use them: nobody sees them, but their texts, pictures and buttons are what the port's pages show and press.
#pragma once
#include "app.h"
Transform* gui(); Transform* window_at(int i); // gui: the object that holds the game's interface in this scene; window_at: a window the port shows as a page
std::string text_of(Transform* t); std::string tidy(const std::string& s); /* without small slips of the typist */ Sprite* sprite_of(Transform* t); bool seen(Transform* t); bool usable(Transform* t); Transform* deep(Transform* t, const char* name); std::vector<Transform*> buttons_of(Transform* t); // without colour marks; seen: switched on; usable: a button that reacts; deep: the first one with that name below it
void press(Transform* t); // after this picture
bool english(); int owned(int item); // owned: how many of an item of the shop; 0 energy drink, 1 wine and chocolates, 2 soup, 3 gym card, 4 eye drops, 5 camera, 6 scroll, 8 potion, 9 glove, 10 chair, 11 dream device
void menu_strip(float a, bool clock, bool names); // the strip in the upper right corner
enum { L_HUD = 2, L_DOCK, L_GUEST, L_HEART, L_COUNT, L_LEAVE, L_SPA, L_STORY, L_RIDE, L_WAY }; // layers of the port inside the game's interface: numbers for GameObject::veil
bool story_on(); void story_scene(); void story_pads(PadState& s); void story_tick(float dt); void story_layer(float alpha); // stories (story.cpp)
Transform* phone_apps(); bool guide_there(); void guide_open(); // the game's help book: only at home
extern int hudAt; // the last picture with the strip at the top
bool quick_takes(V2 at); void quick_peek(); float quick_low(); void page_quick(float); /* quick.cpp: the panel behind the upper edge */ void phone_open(float up = 0); void phone_moves(float x, float in); void phone_peek(); extern float phone_up; // phone.cpp; open: it comes up from that far; peek: a finger lifts it out of its corner
void page_tips(float), page_shares(float); int tips_news(), shares_news(); void apps_tick(); // apps.cpp: hints and shares; how many news each has; tick: now and then, outside of the drawing
struct Extra { int kind, goal, pay; bool done; std::string what; }; Extra extra_today(); bool extra_met(const Extra& e, int parcels, float metres, bool whole); int extra_take(int parcels, float metres, bool whole); // the day's extra order of the delivery ride; take: what it pays, once a day
int unread(); void phone_app(const char* name); // the apps' buttons; unread: contacts with a new message; phone_app: presses one and says why if nothing happens
void home_reset(); // a game has been loaded: the numbers don't count up from the old ones
const float PHONE_DIM = .45f; /* how dark the room gets behind the phone */ void page_phone(float), page_slots(float) /* saves, inside the phone: arg 1 save, 0 load */, page_question(float), page_choose(float), page_shop(float), page_items(float), page_plan(float), page_messages(float), page_guide(float), page_reading(float), page_result(float), page_photo(float), page_status(float), page_choice(float);
void page_title_bar(const char* title, float in); // the look of a page's first line without its back button's reaction (pages.cpp)
const char* plan(int day, int time); // what happens at that time of the week
void ui_deal(int i, int n, const Item& it, Area b); void art(Sprite* s, Area b, float a, float fill = 0); /* a picture of the game; fill: it covers the box, cut off; 0.001 shows the top, 1 the bottom */ bool press1(Transform* t); // press1: a button of the game, not twice within a moment
// ---- minigames and the places without a room (games.cpp)
void games_frame(PadState& s, float dt); void games_draw(); bool game_on(); float game_dark(); /* 1: the game has faded to black */ bool pad_hides_tv(); void games_resume(); /* after a pause */ void ride_hud(float a); bool ride_way(); void walk_still(float dt); void ride_back(); /* its city and road, behind everything */ void big_count(int n, float t, float a); void balcony_draw(); bool pad_meets(V2 p); bool pad_hides_tv(); /* something of the game's interface takes a touch there */ void pad_use(const char* what); // pad_use: a thing in the room by its name (pad.cpp)
void page_ride(float), page_ride_end(float), page_out(float), page_door(float), page_paid(float), page_count(float);
