# e71 (tests only): "now" prints where the game stands: scene, day, time, money, energy, the trip's list
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('host/bot.cpp','// changes a value of the game: name value, or name index value for a list\n','''void bot_now(int frame) { O_TestSO* g = game_now(); if (!g) { LOG("[now] %d %s no game", frame, scene_name().c_str()); return; } std::string hs; for (int i = 0; i < 9; i++) hs += list_bool(g->f_hs_stories, i) ? '1' : '0'; LOG("[now] %d %s day %d (trip %d) time %d money %d energy %d progress %d hs %s inn '%s'", frame, scene_name().c_str(), g->f_days, g->f_days - g->f_prologue_hot_spring_day - 1, g->f_time, g->f_money, g->f_stamina, g->f_progress, hs.c_str(), more_get("inn").c_str()); }
// changes a value of the game: name value, or name index value for a list
''')
sub('host/main.cpp','      if (e.cmd == "state") bot_state(e.a);','      if (e.cmd == "state") bot_state(e.a); if (e.cmd == "now") bot_now(g_frame);')
sub('host/main.cpp','void bot_state(const std::string& a);','void bot_state(const std::string& a); void bot_now(int frame);')
