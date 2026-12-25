import sys,re; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
P='/home/user/ntraholic-vita-port/port/'
sub('engine/app.h','O_NUDGE, O_REPORT, O_N };','O_NUDGE, O_REPORT, O_VITA, O_N };')
sub('engine/app.h','void sys_motion(float& x, float& y); // percent -1','void sys_motion(float& x, float& y); int sys_trophies(uint64_t won); /* the console\'s own trophies, bit 1 is the first one: gives it those it doesn\'t have yet. 0: it has none for us, 1: it is still being asked, 2: there they are */ // percent -1')
sub('engine/app.cpp','{"morning_report", 1, 0, 1}};','{"morning_report", 1, 0, 1}, {"vita_trophies", 1, 0, 1}};')
sub('engine/pages.cpp','{K_SWITCH, O_SAFE, "Safe pictures",','{K_SWITCH, O_VITA, "Vita trophies", "Also on the console itself, with the plugin NoTrpDrm.", nullptr, nullptr}, {K_SWITCH, O_SAFE, "Safe pictures",')
sub('engine/pages.cpp','{"System", I_GEAR, S_SYS, 7}};','{"System", I_GEAR, S_SYS, 8}};')
f='engine/life.cpp'
sub(f,'static double signFrom; void trophy_wait(float seconds)','''static int console; void trophies_send() { // the console gets a trophy when the game's own sign for it has gone, so the two never lie over each other
  static double at; if (ui_in.now < at) return; at = ui_in.now + .5; if (!opt(O_VITA)) { console = 0; return; } all_read(); static uint64_t m; static size_t n = ~(size_t)0; if (n != all.size() * 64 + won.size()) { n = all.size() * 64 + won.size(); m = 0; for (int i = 0; i < TR_N; i++) if (tr_has(i) && std::find(won.begin(), won.end(), i) == won.end()) m |= 2ull << i; } console = sys_trophies(m); }
static double signFrom; void trophy_wait(float seconds)''')
sub(f,'void life_tick() { static double at; sky_sound(); music_tick();','void life_tick() { static double at; sky_sound(); music_tick(); trophies_send();')
sub(f,'if (t.rank == 2) ui_text(UF_TEXT, 16, b.r(), b.b() + 30, "Gold also brings a capsule token", fade(K_MIST, in), RIGHT);','if (console == 2 && has) { const float w = ui_text(UF_TEXT, 16, b.r(), b.b() + 30, "Also on this Vita", fade(K_MIST, in), RIGHT); sk_px("ic_tick", b.r() - w - 15, b.b() + 24, in); } else if (t.rank == 2) ui_text(UF_TEXT, 16, b.r(), b.b() + 30, "Gold also brings a capsule token", fade(K_MIST, in), RIGHT);')
f='vita/main.cpp'
sub(f,'static double waited; void gfx_swap() { double a = real_now(); vglSwapBuffers(GL_FALSE);','void trophies_start(); bool trophies_window(); static bool window; // trophy.cpp\nstatic double waited; void gfx_swap() { window = trophies_window(); double a = real_now(); vglSwapBuffers(window ? GL_TRUE : GL_FALSE);')
sub(f,'  scene_request(0); double last = real_now()','  if (opt(O_VITA)) trophies_start(); scene_request(0); double last = real_now()')
sub(f,'sceAppUtilInit(&ip, &bp);','sceAppUtilInit(&ip, &bp); SceCommonDialogConfigParam dp; sceCommonDialogConfigParamInit(&dp); dp.language = (SceSystemParamLang)param(SCE_SYSTEM_PARAM_ID_LANG, SCE_SYSTEM_PARAM_LANG_ENGLISH_US); dp.enterButtonAssign = (SceSystemParamEnterButtonAssign)param(SCE_SYSTEM_PARAM_ID_ENTER_BUTTON, SCE_SYSTEM_PARAM_ENTER_BUTTON_CROSS); sceCommonDialogSetConfigParam(&dp);')
sub('vita/CMakeLists.txt','set_source_files_properties(${PORTSRC} main.cpp PROPERTIES','set_source_files_properties(${PORTSRC} main.cpp trophy.cpp PROPERTIES')
sub('vita/CMakeLists.txt','add_executable(ntraholic ${GENSRC} ${PORTSRC} main.cpp)','add_executable(ntraholic ${GENSRC} ${PORTSRC} main.cpp trophy.cpp)')
sub('vita/CMakeLists.txt','SceMotion_stub ScePhotoExport_stub ','SceMotion_stub SceNpTrophy_stub_weak ScePhotoExport_stub_weak ')
sub('vita/CMakeLists.txt','  FILE sce_sys/manual/001.png sce_sys/manual/001.png','  FILE sce_sys/trophy/NTRA00001_00/TROPHY.TRP sce_sys/trophy/NTRA00001_00/TROPHY.TRP\n  FILE sce_sys/manual/001.png sce_sys/manual/001.png')
sub('host/main.cpp','bool sys_photo(const std::vector<uint8_t>& d, std::string& where) {','int sys_trophies(uint64_t won) { static const bool on = getenv("TROPHIES"); static uint64_t has; if (!on) return 0; for (uint64_t m; (m = won & ~has);) { LOG("[trophies] %d", __builtin_ctzll(m)); has |= m & -m; } return 2; }\nbool sys_photo(const std::vector<uint8_t>& d, std::string& where) {')
