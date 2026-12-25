# e73 (tests only): "bot read": reads every story that begins by itself; "bot trip": also sleeps at the inn whenever nothing is going on, and says where the game stands at every change
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
B='host/bot.cpp'
sub(B,'else if (what == "hands") { mode = 5;','else if (what == "read" || what == "trip") { always = what == "trip" ? 2 : 1; story = "(any)"; mode = 1; player = "story_scripter"; wait_ = 60; storySeen = false; storyLines = answers = 0; } else if (what == "hands") { mode = 5;')
sub(B,'extern bool g_logItems; void bot_start(','void bot_now(int frame); static int always; extern bool g_logItems; void bot_start(')
sub(B,'story.c_str(), storyLines, answers, frame); mode = 0; if (getenv("BOT_QUIT")) quitAt = frame + 90; } return true; }','story.c_str(), storyLines, answers, frame); if (always) { storySeen = false; storyLines = answers = 0; } else mode = 0; if (getenv("BOT_QUIT")) quitAt = frame + 90; } if (always == 2) trip(frame); return true; }')
sub(B,'bool bot_frame(int frame) { // true: keep running even if the game wants to quit\n','''static void trip(int frame) { // the ten days at the inn without doing anything but sleep
  static uint32_t was; static int still; O_TestSO* g = game_now(); if (!g) return; uint32_t h = (uint32_t)(g->f_days * 8 + g->f_time) * 512u; for (int i = 0; i < 9; i++) h += (uint32_t)list_bool(g->f_hs_stories, i) << i; if (h != was) { was = h; still = 0; bot_now(frame); return; }
  if (scene_name() != "hot_spring" || page_any() || ++still < 12) return; still = 0; bot_show("timeline/sleep", false); bot_show("timeline/sleep", true); }
bool bot_frame(int frame) { // true: keep running even if the game wants to quit
''')
