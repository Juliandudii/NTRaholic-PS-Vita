// What the platform side (PC test program or console) tells the engine about its input devices.
#pragma once
void pad_mouse(float x, float y); void pad_mouse_button(int b, bool down); void pad_key(const char* name, bool down); void pad_wheel(float y); bool pad_story_tap(); void pad_where(float& x, float& y); // x, y: 1920x1080, from the bottom left
extern bool g_cursor; extern float g_cursorAt[2]; // draw the pointer (while playing with the buttons), and where
extern bool g_padLog; bool pressable(struct TypeInfo* t); struct GameObject* mouse_target(struct V2 p); struct GameObject* mouse_top(struct V2 p); /* top: also things that don't react */ struct GameObject* hovered(); void scripts_on(struct TypeInfo* const* t, struct Mono** out, int n); // for pad.cpp
bool pad_cam_asks(); bool pad_cam_place(float& x, float& y); void pad_scroll_read(float& w); // the camera scripts' own view of the mouse
// pad_story_tap: a story is on and there is nothing to press under the pointer, so a tap there means "next line"
