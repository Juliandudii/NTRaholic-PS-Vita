// The console's buttons, sticks and touch screen as one state per frame; pad.cpp decides what they do.
#pragma once
#include <stdint.h>
enum : uint32_t { PB_OK = 1, PB_BACK = 2, PB_SQUARE = 4, PB_TRI = 8, PB_L = 16, PB_R = 32, PB_UP = 64, PB_DOWN = 128, PB_LEFT = 256, PB_RIGHT = 512, PB_START = 1024, PB_SELECT = 2048 };
struct PadState { uint32_t buttons = 0; float lx = 0, ly = 0, rx = 0, ry = 0; int touches = 0; float tx[2] = {0, 0}, ty[2] = {0, 0}; int tid[2] = {1, 2}; bool rear = false; float bx = 0, by = 0; }; // sticks: -1 to 1, right and up; fingers: 1920x1080 from the bottom left, tid: which finger it is, from 1 on; rear: a finger on the back, as seen from the front
void pad_frame(const PadState& s, float dt); // once per frame, before loop_frame
void pad_draw(); // names of the things in the room, what is chosen
bool pad_looks(); /* the view of this place can be moved */ void pad_names(); /* shows for a few seconds what everything is called, or stops that */ bool pad_extra_cam(struct V2& v); // rear touch pad and tilting move the camera
