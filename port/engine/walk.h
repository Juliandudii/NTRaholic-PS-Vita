// The player's figure walks through the rooms: with the left stick, or to where the floor is touched. The original only has it standing there.
#pragma once
#include "engine.h"
struct PadState;
void walk_still(float dt); /* the same without anybody at the stick */ void walk_frame(PadState& s, float dt); // takes the left stick while the figure can walk
void walk_scene(); // a scene has been loaded: the figure stands where the game puts it
bool walk_on(); bool walk_going(); // on: it is on the screen and can be moved; going: it walks right now
bool walk_to(V2 world); bool walk_floor(V2 world); bool walk_open(V2 world); bool walk_pool(V2 world); /* a spot of the street's ground that can be seen: the rain lands there */ // to: a touch on the floor sends it there; false: no floor there
float walk_far(GameObject* thing, V2 lo, V2 hi); // from its feet to a thing's foot, in steps of the floor; lo, hi: the thing's area in the world
bool walk_cam(V2& v); // the camera has to follow: at this speed, in pixels of the 1920x1080 screen
void walk_draw(); // the mark where a touch sent it
V2 walk_head(); V2 walk_feet(); V2 walk_dir(); // in the world
// for render.cpp: the figure as a net of points, which lets its legs swing
struct SpriteRenderer; struct WalkNet { struct Texture* tex = nullptr; std::vector<V2> pos, uv; std::vector<uint16_t> idx; V2 at; float fine = 100; /* pixels of its picture in one unit of the room */ float shadow = 0; /* its size */ float alpha = 1; };
extern bool g_walk; extern int g_walkTop; /* sprites up to this order stand on the floor with it, later ones are always in front */ const WalkNet& walk_net(); int walk_place(SpriteRenderer* r); // the figure is shown; place: 1 this picture belongs in front of the figure, 0 behind it
