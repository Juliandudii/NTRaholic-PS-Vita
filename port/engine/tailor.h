// What the port changes in the game to fit the console: button pictures and words, the controls page, the pointer speed.
#pragma once
#include <string>
bool tailor_open(const std::string& dir, bool swapped);           // reads port.pack and texts.tsv; swapped: this console confirms with the circle
void tailor_texts(struct Mono* source);                            // changes words in one of the game's text tables, before it wakes up
void tailor_scene(const std::string& scene);                      // changes objects of a scene that was just loaded
std::string pref_get(const char* key, const std::string& def); void pref_set(const char* key, const std::string& value); // loop.cpp
void tailor_frame(float dt);                                        // every frame: the size of the phone
int pointer_speed(); // 1 to 5
