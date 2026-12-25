// What the platform layer needs from the sound code.
#pragma once
#include <stdint.h>
#include <string>
bool sounds_open(const std::string& file); // sounds.pack made by the converter
void audio_mix(int16_t* out, int frames);  // next stereo block at 44.1 kHz; call it from one thread only
void audio_silence();
void audio_hold(bool on); int audio_talk(struct GameObject* g); void audio_say(int sound); bool audio_saying(int sound); /* talk: the sound that object plays now, or -1; say: a line from the log, also while the game stands still */ void audio_levels(float music, float effects); // for the port's own pages (app.cpp)
enum { BL_MOVE, BL_OK, BL_BACK, BL_NO, BL_SAVE, BL_TICK, BL_SHUTTER, BL_COUNT, BL_COIN, BL_POP, BL_LAND, BL_GOOD, BL_OVER, BL_FAN, BL_MEW, BL_WATER, BL_RUB, BL_CRANK, BLIPS }; void audio_blip(int kind, float vol, float pitch = 1);
void audio_rain(float level, float bright); void audio_thunder(float power); void audio_purr(float level); // calculated while they last; bright: 1 outside, less behind a window
bool audio_track(int64_t pid, float vol = .08f, bool loop = true); float audio_track_at(float& len); /* seconds; len: of how many */ bool audio_track_over(); /* it came to its end by itself */ void audio_track_spin(float speed); /* 1: as recorded, 0: it stands still */ void audio_track_loop(bool on); int64_t audio_game_music(); int64_t audio_track_now(); /* music of the player's own choice in place of the game's, 0: none */ bool audio_music(); /* the game itself plays music now */
