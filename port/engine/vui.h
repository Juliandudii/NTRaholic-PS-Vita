// The port's own interface: drawing, text and input. Everything is described anew for every picture.
// Unit: pixels of the console's screen, 960 x 540 (without its two black rows above and below), from the top left.
#pragma once
#include "gfx.h"
#include "icons.h"
#include "pad.h"
typedef uint32_t Ink; // a colour as the vertices want it: 0xAABBGGRR
constexpr Ink ink(uint32_t rgb, float a = 1) { return (rgb >> 16 & 255) | (rgb & 0xff00) | (rgb & 255) << 16 | (uint32_t)(a * 255 + .5f) << 24; }
constexpr Ink fade(Ink c, float a) { return (c & 0xffffff) | (uint32_t)((c >> 24) * (a < 0 ? 0 : a > 1 ? 1 : a) + .5f) << 24; }
Ink blend(Ink a, Ink b, float t);
// the few colours of all menus
constexpr Ink C_INK = ink(0x1B0A18), C_PANEL = ink(0x2A1226), C_RAISED = ink(0x40203A), C_LINE = ink(0x6B3A5E), C_PAPER = ink(0xFFEFF7), C_SOFT = ink(0xD6A9C4), C_PINK = ink(0xFF3FB4), C_GOLD = ink(0xFFC94D), C_BAD = ink(0xFF6B6B), C_GOOD = ink(0x7FE0A8);
struct Area { float x, y, w, h; bool has(V2 p) const { return p.x >= x && p.y >= y && p.x < x + w && p.y < y + h; } Area in(float d) const { return {x + d, y + d, w - 2 * d, h - 2 * d}; } float r() const { return x + w; } float b() const { return y + h; } V2 mid() const { return {x + w / 2, y + h / 2}; } };
enum UiFont { UF_TEXT, UF_BOLD, UF_BRUSH, UF_ICON, UF_PLAIN, UF_STRONG }; extern bool ui_plain; /* TEXT and BOLD are the letters the game itself writes with, not the round ones of the menus: for everything that belongs to its windows */ enum { LEFT, MID, RIGHT };

// ---- drawing
void ui_rect(Area b, Ink c); void ui_round(Area b, float r, Ink c); void ui_ring(Area b, float r, float width, Ink c); void ui_disc(float x, float y, float r, Ink c); void ui_arc(float x, float y, float r, float width, float from, float to, Ink c); void ui_line(V2 a, V2 b, float width, Ink c); int ui_poly(const V2* p, int n, Ink c); void ui_corners(Area b, Ink c); // convex shapes with smooth edges; angles in turns, clockwise from the top
void ui_step(Area b, int n, float u, Ink top, Ink low); void ui_step_ring(Area b, int n, float u, Ink c); /* corners in n steps of u pixels, like the windows of the game */ void ui_cut(Area b, float cut, Ink top, Ink low); void ui_cut_ring(Area b, float cut, float width, Ink c); /* the same, by the size of the corner */ void ui_round(Area b, float r, Ink top, Ink low); void ui_poly(const V2* p, int n, Area b, Ink top, Ink low); // top, low: the colour changes from the box's top to its bottom
void ui_fade(Area b, Ink top, Ink bottom); void ui_side(Area b, Ink left, Ink right); void ui_mesh(const V2* p, const Ink* c, int n, const uint16_t* t, int nt); // mesh: triangles as they are, without soft edges
float ui_width(UiFont f, float px, const std::string& s);
float ui_text(UiFont f, float px, float x, float base, const std::string& s, Ink c, int align = LEFT, float room = 0); // base: the letters' base line; room: what doesn't fit ends in dots; returns the width
float ui_text2(UiFont f, float px, float x, float base, const std::string& s, Ink c, Ink edge, int align = LEFT, float room = 0, int wide = 1); // letters with an edge around them, 1 to 3: how wide
float ui_para(UiFont f, float px, Area b, const std::string& s, Ink c, float line = 0, int align = LEFT, bool draw = true, int most = 99); // wrapped text from the top of the box; returns its height. {name} in the text stands for an icon, like {b_cross}
int ui_wrap(UiFont f, float px, float room, const std::string& s, std::vector<std::string>& out);
void ui_icon(char32_t i, float x, float y, float px, Ink c); // around a middle
void ui_pic(Texture* t, Area b, Ink c = ~0u, Area part = {0, 0, 1, 1}); void ui_sprite(Sprite* s, Area b, Ink c = ~0u, bool mirrored = false, float turn = 0); void ui_sprite_in(Sprite* s, Area b, Area cut, Ink c, float slope = 0, float under = 9, float lean = 0, float (*thin)(V2) = nullptr /* how much of it is left at a point of the screen */); /* slope: how much the upper and lower side of cut go down for one to the right; under: the lower side, if it goes another way; lean: how much the sprite itself does */ void ui_quad(Sprite* s, const V2* corners, Ink c = ~0u, float upto = 1); void ui_mask(const char* name, Area b, Ink c, Area part = {0, 0, 1, 1}); // part: from the top left, 0 to 1; mask: a brush stroke of port.pack
void ui_clip(Area b); void ui_unclip(); void ui_soft(float top, float low); // what is in the list fades out over so many pixels at its upper and lower edge, until ui_scroll_end
void ui_push(V2 pivot, float scale, V2 shift = {0, 0}, float alpha = 1, float turn = 0); void ui_pop(); // what is drawn between them grows, moves, fades and turns (1 is once around) together. What a finger can touch stays where it is described
void ui_open(); bool letters_open(const std::string& file); void ui_flush(); void ui_close(); // around a picture; flush: what follows is drawn by somebody else

// ---- input
struct UiIn { uint32_t hit = 0, held = 0, step = 0; /* step: D-pad and left stick with repeats */ bool touch = false, down = false, up = false, drag = false, pad = false; /* pad: buttons are being used, so the chosen thing is marked */ V2 at{0, 0}, start{0, 0}, move{0, 0}, vel{0, 0}; /* of the finger, also in the picture in which it is lifted */ int axis = 0; /* once it has moved: 1 to the side, 2 up or down */ float far = 0; /* how far it was from its start at the most */ double downAt = 0; float rx = 0, ry = 0, dt = 0; double now = 0; };
extern bool ui_swapped; /* this console confirms with the circle */ extern UiIn ui_in; void ui_input(const PadState& s, float dt); void ui_quiet(); // quiet: forgets what is held, when a page opens or closes
extern bool ui_page, ui_edge; // set by app.cpp: a page is open: a second finger counts, and something small is hit from beside it; edge: a finger that comes in from the left edge goes back
struct Item { bool on = false, held = false, hit = false; float glow = 0, push = 0; }; // on: chosen by the buttons; held: a finger is on it; hit: pressed now; glow: 0 to 1, follows "on" smoothly; push: how far it is pressed in, springs back beyond 0
void ui_dip(const Item& i, Area b); // ui_push for a thing that gives way under the finger; ends with ui_pop
bool ui_long(uint32_t id); /* after ui_item: a finger has rested on it for half a second; letting go is no hit any more */ void ui_cancel(); // cancel: the finger does something else now, lifting it presses nothing
int ui_pager(uint32_t id, Area a, int at, int n, float width, float& shift); // views side by side that follow the finger inside a; at: the one now, n: how many; returns the one it turns to; shift: where the view is, in pages
float ui_spring(uint32_t id, float to, float stiff = 260, float damp = 20); void ui_spring_set(uint32_t id, float x, float v = 0); // a number that swings to its target
inline float out3(float t) { t = t < 0 ? 0 : t > 1 ? 1 : t; t = 1 - t; return 1 - t * t * t; } inline float out_back(float t, float s = 1.7f) { t = (t < 0 ? 0 : t > 1 ? 1 : t) - 1; return 1 + (s + 1) * t * t * t + s * t * t; } // from 0 to 1: quick, then slow; the same but a little too far first
Item ui_item(uint32_t id, Area b, bool usable = true, bool bracket = true); void ui_focus(uint32_t id, bool now = false); uint32_t ui_focused(); bool ui_moved(); // bracket: the corners around the chosen thing
extern bool ui_dead, ui_finger; extern uint32_t ui_grab; /* a slider or something else follows the finger: lists stand still */ bool ui_takes(V2 p); void ui_no_touch(); void ui_own(PadState& s); // dead: what is described now only shows; finger: it reacts to touch only, the buttons don't reach it; takes: a finger here meets something of the port; no_touch: this finger belongs to the game; own: takes the finger that leads out of what the game gets
float ui_scroll(uint32_t id, Area view, float content, Ink bar = fade(C_LINE, .9f), float off = 7); void ui_scroll_end(); void ui_scroll_to(uint32_t id, float at); // between them, things of a list are placed at y - returned value
extern bool ui_calm; /* nothing glides */ float ui_ease(uint32_t id, float to, float speed = 14); float ui_ease_set(uint32_t id, float v); // a number that moves to its target
constexpr uint32_t uid(const char* s, uint32_t n = 0) { uint32_t h = 2166136261u ^ n * 16777619u; while (*s) h = (h ^ (uint8_t)*s++) * 16777619u; return h | 1; }
void ui_sound(int kind); enum { US_MOVE, US_OK, US_BACK, US_NO, US_SAVE, US_TICK, US_SHUTTER, US_COUNT };
