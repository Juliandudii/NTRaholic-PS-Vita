// Native parts of animation, audio, physics and fonts.
#pragma once
#include "engine.h"
UObj* make_part(int cls); UObj* make_physics(int cls); UObj* make_audio(int cls); UObj* make_anim(int cls); UObj* make_font(int cls);
struct Camera; GameObject* pick2d(Camera* c, V2 world, bool (*wants)(GameObject*)); // topmost 2D collider under a point
void col_boxes(std::vector<std::pair<GameObject*, V4>>& out, bool (*wants)(GameObject*)); void mouse_boxes(std::vector<std::pair<GameObject*, V4>>& out); // world boxes (left, bottom, right, top) of the active ones; mouse_boxes: those that listen to the mouse
struct Keyf { float t, v, in, out; int wm; float iw, ow; }; struct Curve { std::vector<Keyf> k; int pre = 2, post = 2; }; float curve_eval(const Curve& c, float t); void* curve_read(Rd& r); void* curve_copy(void* p); static_assert(sizeof(Keyf) == 28, "keyframe");
TypeInfo* script_type(SFile* f, PP p);
