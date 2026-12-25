// The console's side of the port: start-up checks, screen, touch and buttons, sound, clock, log file.
#include "../engine/disk.h"
#include "gfx.h"
#include "gl.h"
#include "sys.h"
#include "app.h"
#include "audio.h"
#include "tailor.h"
#include <psp2/apputil.h>
#include <psp2/common_dialog.h>
#include <psp2/audioout.h>
#include <psp2/ctrl.h>
#include <psp2/display.h>
#include <psp2/io/fcntl.h>
#include <psp2/io/stat.h>
#include <psp2/kernel/clib.h>
#include <psp2/kernel/processmgr.h>
#include <psp2/kernel/sysmem.h>
#include <psp2/motion.h>
#include <psp2/photoexport.h>
#include <psp2/power.h>
#include <psp2/rtc.h>
#include <psp2/sysmodule.h>
#include <psp2/system_param.h>
#include <psp2/touch.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include <atomic>
#include <malloc.h>
#include <png.h>
#include <stdarg.h>
// memory: 365 MB with ATTRIBUTE2=12. C++ objects and sound: newlib heap; C# objects, the packed objects and small pictures: own blocks; the rest and the 112 MB of video memory belong to vitaGL
extern "C" { int _newlib_heap_size_user = 80 << 20; unsigned int sceUserMainThreadStackSize = 4 << 20; } static const size_t MANAGED_HEAP = 72u << 20;
extern std::string g_fontDir; extern size_t g_texBudget; extern bool g_texPlain; void tex_area(void* p, size_t n); extern int g_texFull; extern int g_drawCalls, g_tris; void render_init(int x, int y, int w, int h); size_t gc_used_blocks(); void audio_mix(int16_t* out, int frames);
extern "C" void UnityEngine_Random_InitState(int32_t s);

static bool glOn; // vitaGL runs and owns the video memory
// ---- log: a small thread writes it, because the memory card can take longer than a picture stays on the screen; it runs before everything else on its core, so that also the last lines before a crash get there
static SceUID logFd = -1, logMx, logIo, logSem = -1; static std::string dataDir, logText;
static void log_out() { sceKernelLockMutex(logIo, 1, nullptr); std::string t; sceKernelLockMutex(logMx, 1, nullptr); t.swap(logText); sceKernelUnlockMutex(logMx, 1); if (!t.empty()) sceIoWrite(logFd, t.data(), t.size()); sceKernelUnlockMutex(logIo, 1); }
static int log_thread(SceSize, void*) { for (;;) { sceKernelWaitSema(logSem, 1, nullptr); log_out(); } }
static void log_open(const std::string& f) { logMx = sceKernelCreateMutex("log", 0, 0, nullptr); logIo = sceKernelCreateMutex("log file", 0, 0, nullptr); logFd = sceIoOpen(f.c_str(), SCE_O_WRONLY | SCE_O_CREAT | SCE_O_TRUNC, 0777); SceUID t = sceKernelCreateThread("log", log_thread, 0x10000100 - 4, 16 << 10, 0, SCE_KERNEL_CPU_MASK_USER_1, nullptr); if (t < 0) return; logSem = sceKernelCreateSema("log", 0, 0, 0x7fffffff, nullptr); sceKernelStartThread(t, 0, nullptr); }
static void log_close() { if (logFd < 0) return; log_out(); sceIoClose(logFd); logFd = -1; }
void vita_log(const char* fmt, ...) { char b[1400]; va_list a; va_start(a, fmt); int n = vsnprintf(b, sizeof b - 1, fmt, a); va_end(a); if (n < 0) return; if (n > (int)sizeof b - 2) n = sizeof b - 2; b[n++] = '\n'; b[n] = 0; sceClibPrintf("%s", b); if (logFd < 0) return; sceKernelLockMutex(logMx, 1, nullptr); static int total; if (total < 4 << 20) { logText.append(b, (size_t)n); total += n; } sceKernelUnlockMutex(logMx, 1); if (logSem >= 0) sceKernelSignalSema(logSem, 1); else log_out(); }

// ---- message on a plain screen, for problems that stop the start; needs neither vitaGL nor the data
[[noreturn]] static void message(const std::string& title, const std::string& text) {
  LOG("[stopped] %s: %s", title.c_str(), text.c_str()); const int W = 960, H = 544; uint32_t* fb = nullptr; if (glOn) { glClear(GL_COLOR_BUFFER_BIT); vglSwapBuffers(GL_FALSE); glFinish(); sceDisplayWaitVblankStartMulti(3); /* the first drawing ends vitaGL's splash screen, which would cover the message */ fb = (uint32_t*)vglForceAllocAligned(256 << 10, 960 * 544 * 4, GL_TRUE); } else { SceUID id = sceKernelAllocMemBlock("message", SCE_KERNEL_MEMBLOCK_TYPE_USER_CDRAM_RW, 2 << 20, nullptr); void* p = nullptr; if (id >= 0) sceKernelGetMemBlockBase(id, &p); fb = (uint32_t*)p; }
  if (fb) { for (int i = 0; i < W * H; i++) fb[i] = 0xff2a1c1a; FT_Library l; FT_Face f; if (!FT_Init_FreeType(&l) && !FT_New_Face(l, "app0:fonts/PortSans-Regular.ttf", 0, &f)) {
      auto put = [&](const std::string& s, int x0, int& y, int px, uint32_t col) { FT_Set_Pixel_Sizes(f, 0, px); int x = x0; auto width = [&](const std::string& w) { int n = 0; for (unsigned char c : w) if (!FT_Load_Char(f, c, FT_LOAD_DEFAULT)) n += f->glyph->advance.x >> 6; return n; }; std::string word; auto flush = [&] { if (word.empty()) return; if (x + width(word) > W - x0) { x = x0; y += px * 3 / 2; } for (unsigned char c : word) { if (FT_Load_Char(f, c, FT_LOAD_RENDER)) continue; FT_GlyphSlot g = f->glyph; for (unsigned r = 0; r < g->bitmap.rows; r++) for (unsigned q = 0; q < g->bitmap.width; q++) { int X = x + g->bitmap_left + (int)q, Y = y - g->bitmap_top + (int)r; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; uint32_t a = g->bitmap.buffer[r * g->bitmap.pitch + q], d = fb[Y * W + X], o = 0xff000000; for (int k = 0; k < 24; k += 8) o |= (((d >> k & 255) * (255 - a) + (col >> k & 255) * a) / 255) << k; fb[Y * W + X] = o; } x += g->advance.x >> 6; } word.clear(); };
        for (char c : s) { if (c == '\n') { flush(); x = x0; y += px * 3 / 2; } else { word += c; if (c == ' ') flush(); } } flush(); y += px * 2; };
      int y = 110; put(title, 60, y, 34, 0xffffffff); put(text, 60, y, 21, 0xffd8d8d8); y = 500; put("Press X or O to close.", 60, y, 18, 0xffa0a0a0); }
    SceDisplayFrameBuf d{}; d.size = sizeof d; d.base = fb; d.pitch = W; d.pixelformat = SCE_DISPLAY_PIXELFORMAT_A8B8G8R8; d.width = W; d.height = H; sceDisplaySetFrameBuf(&d, SCE_DISPLAY_SETBUF_NEXTFRAME); }
  SceCtrlData c{}; do { sceKernelDelayThread(50000); sceCtrlPeekBufferPositive(0, &c, 1); } while (c.buttons & (SCE_CTRL_CROSS | SCE_CTRL_CIRCLE)); do { sceKernelDelayThread(50000); sceCtrlPeekBufferPositive(0, &c, 1); } while (!(c.buttons & (SCE_CTRL_CROSS | SCE_CTRL_CIRCLE))); log_close(); sceKernelExitProcess(0); for (;;) sceKernelDelayThread(1000000); }
void gfx_failed(const char* what) { message("The game can't draw", std::string(what) + "\n\nPlease install libshacccg.suprx again (it belongs to ur0:data) and restart the console. Details are in log.txt in the game's data folder."); }

// ---- what the engine asks for
std::string persistent_dir() { return dataDir + "/save"; } double real_now() { return sceKernelGetProcessTimeWide() * 1e-6; }
static bool there(const std::string& p) { SceIoStat s; return sceIoGetstat(p.c_str(), &s) >= 0; }
static int param(int id, int def) { int v = def; return sceAppUtilSystemParamGetInt(id, &v) < 0 ? def : v; }
int sys_language() { switch (param(SCE_SYSTEM_PARAM_ID_LANG, SCE_SYSTEM_PARAM_LANG_ENGLISH_US)) { case SCE_SYSTEM_PARAM_LANG_JAPANESE: return 22; case SCE_SYSTEM_PARAM_LANG_KOREAN: return 23; case SCE_SYSTEM_PARAM_LANG_CHINESE_S: return 40; case SCE_SYSTEM_PARAM_LANG_CHINESE_T: return 41; default: return 10; } } // Unity's numbers
void sys_power(int& percent, bool& charging) { static double at = -99; static int p = -1; static bool c; if (double t = real_now(); t - at > 5) { at = t; p = scePowerGetBatteryLifePercent(); if (p < 0 || p > 100) p = -1; c = scePowerIsBatteryCharging(); } percent = p; charging = c; } // asking takes the console some time
void sys_clock(tm& t) { SceDateTime d{}; sceRtcGetCurrentClockLocalTime(&d); t.tm_year = d.year - 1900; t.tm_mon = d.month - 1; t.tm_mday = d.day; t.tm_hour = d.hour; t.tm_min = d.minute; t.tm_sec = d.second; }
void sys_motion(float& x, float& y) { // the pull of gravity along the screen's edges: 0 when it lies flat, 1 or -1 when that edge points down
  static bool on; if (!on) { on = true; sceMotionStartSampling(); } SceMotionState m; memset(&m, 0, sizeof m); if (sceMotionGetState(&m) < 0) { x = y = 0; return; } x = -m.acceleration.x; y = -m.acceleration.y; if (!std::isfinite(x) || !std::isfinite(y)) x = y = 0; }
bool sys_photo(const std::vector<uint8_t>& png, std::string& where) { // into the Photos app; if the console refuses, as a file beside the saves
  static bool loaded; if (!loaded) loaded = sceSysmoduleLoadModule(SCE_SYSMODULE_PHOTO_EXPORT) >= 0; int r = -1; if (loaded) { PhotoExportParam p; memset(&p, 0, sizeof p); p.version = 0x03150021; std::vector<uint8_t> work(64 << 10); char out[1024] = ""; r = scePhotoExportFromData(png.data(), png.size(), &p, work.data(), nullptr, nullptr, out, sizeof out); if (r >= 0) { where = "Photos"; LOG("[photo] %s", out); return true; } } LOG("[photo] the Photos app said %08x", r);
  std::string dir = dataDir + "/pictures"; sceIoMkdir(dir.c_str(), 0777); tm t{}; sys_clock(t); char n[64]; snprintf(n, sizeof n, "/%04d-%02d-%02d_%02d%02d%02d.png", t.tm_year + 1900, t.tm_mon + 1, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec); SceUID f = sceIoOpen((dir + n).c_str(), SCE_O_WRONLY | SCE_O_CREAT | SCE_O_TRUNC, 0777); if (f < 0) return false; bool ok = sceIoWrite(f, png.data(), png.size()) == (int)png.size(); sceIoClose(f); where = "the game's data folder"; return ok; }
void trophies_start(); bool trophies_window(); static bool window; // trophy.cpp
static double waited; void gfx_swap() { window = trophies_window(); double a = real_now(); vglSwapBuffers(window ? GL_TRUE : GL_FALSE); waited += real_now() - a; }
static int thread_main(SceSize, void* a) { (*(void (**)())a)(); return sceKernelExitDeleteThread(0); }
void* sys_block(size_t n) { n = (n + 4095) & ~(size_t)4095; SceUID id = sceKernelAllocMemBlock("data", SCE_KERNEL_MEMBLOCK_TYPE_USER_RW, n, nullptr); void* p = nullptr; if (id < 0 || sceKernelGetMemBlockBase(id, &p) < 0) { LOG("no memory block of %u KB: %08x", (unsigned)(n >> 10), id); return nullptr; } return p; }
size_t sys_spare() { SceKernelFreeMemorySizeInfo i; memset(&i, 0, sizeof i); i.size = sizeof i; if (sceKernelGetFreeMemorySize(&i) < 0) return 0; const int leave = (24 + 36) << 20; return i.size_user > leave ? (size_t)(i.size_user - leave) : 0; } // vitaGL leaves 24 MB to the system; it needs some 20 MB itself for pictures that don't fit into the video memory
void sys_thread(void (*fn)(), int kind) { SceUID t = sceKernelCreateThread(kind == T_AUDIO ? "sound" : kind == T_DISK ? "saves" : "pictures", thread_main, kind == T_AUDIO ? 0x10000100 - 24 : kind == T_DISK ? 0x10000100 + 4 : 0x10000100 + 8, 256 << 10, 0, kind == T_AUDIO ? SCE_KERNEL_CPU_MASK_USER_2 : SCE_KERNEL_CPU_MASK_USER_1, nullptr); if (t < 0) { LOG("no thread: %08x", t); return; } sceKernelStartThread(t, sizeof fn, &fn); }

// ---- sound: one thread mixes a few blocks ahead, the other hands them to the console
enum { BLOCK = 512, BLOCKS = 6 }; static int16_t pcm[BLOCKS][BLOCK * 2] __attribute__((aligned(64))); static Sem *freeB, *fullB; static volatile bool soundOff;
static void mixer() { for (int i = 0;; i = (i + 1) % BLOCKS) { freeB->wait(); if (soundOff) memset(pcm[i], 0, sizeof pcm[i]); else audio_mix(pcm[i], BLOCK); fullB->post(); } }
static void speaker() { int port = sceAudioOutOpenPort(SCE_AUDIO_OUT_PORT_TYPE_BGM, BLOCK, 44100, SCE_AUDIO_OUT_MODE_STEREO); if (port < 0) { LOG("no sound output: %08x", port); return; } int vol[2] = {SCE_AUDIO_VOLUME_0DB, SCE_AUDIO_VOLUME_0DB}; sceAudioOutSetVolume(port, (SceAudioOutChannelFlag)(SCE_AUDIO_VOLUME_FLAG_L_CH | SCE_AUDIO_VOLUME_FLAG_R_CH), vol); sceKernelChangeThreadPriority(sceKernelGetThreadId(), 0x10000100 - 32); /* the console takes 32 above and 31 below the usual priority, no more */
  for (int i = 0, last = -1;; i = (i + 1) % BLOCKS) { fullB->wait(); sceAudioOutOutput(port, pcm[i]); if (last >= 0) freeB->post(); last = i; } } // the console still reads the block before this one until the call returns

// ---- controls: only read here
static double lastInput; static bool swapped; // swapped: consoles from Japan confirm with the circle
static PadState controls() {
  SceCtrlData c{}; sceCtrlPeekBufferPositive(0, &c, 1); PadState s; SceTouchData peek[8] = {}, t{}; { // the panel is asked for its last eight answers: a tap that came and went between two pictures counts too
    static SceUInt64 seen; static bool was; int n = std::min(8, sceTouchPeek(SCE_TOUCH_PORT_FRONT, peek, 8)), last = 0; for (int i = 1; i < n; i++) if (peek[i].timeStamp > peek[last].timeStamp) last = i; if (n > 0) { t = peek[last]; if (!t.reportNum && !was && seen) { SceUInt64 at = seen; for (int i = 0; i < n; i++) if (peek[i].reportNum && peek[i].timeStamp > at) { at = peek[i].timeStamp; t = peek[i]; } } seen = peek[last].timeStamp; } was = t.reportNum; }
  static const uint32_t keys[][2] = {{SCE_CTRL_CROSS, PB_OK}, {SCE_CTRL_CIRCLE, PB_BACK}, {SCE_CTRL_SQUARE, PB_SQUARE}, {SCE_CTRL_TRIANGLE, PB_TRI}, {SCE_CTRL_LTRIGGER, PB_L}, {SCE_CTRL_RTRIGGER, PB_R}, {SCE_CTRL_UP, PB_UP}, {SCE_CTRL_DOWN, PB_DOWN}, {SCE_CTRL_LEFT, PB_LEFT}, {SCE_CTRL_RIGHT, PB_RIGHT}, {SCE_CTRL_START, PB_START}, {SCE_CTRL_SELECT, PB_SELECT}};
  for (auto& k : keys) if (c.buttons & k[0]) s.buttons |= swapped && (k[1] & (PB_OK | PB_BACK)) ? k[1] ^ (PB_OK | PB_BACK) : k[1];
  auto stick = [](uint8_t v) { float f = (v - 127.5f) / 127.5f, a = fabsf(f); return a < .2f ? 0.f : (f < 0 ? -1 : 1) * (a - .2f) / .8f; }; s.lx = stick(c.lx); s.ly = -stick(c.ly); s.rx = stick(c.rx); s.ry = -stick(c.ry);
  auto lim = [](float v, float m) { return std::max(0.f, std::min(m, v)); }; s.touches = std::min((int)t.reportNum, 2); for (int i = 0; i < s.touches; i++) { s.tid[i] = t.report[i].id + 1; s.tx[i] = lim(t.report[i].x * (SCREEN_W / 1920.f), SCREEN_W - 1.f); s.ty[i] = lim(SCREEN_H - (t.report[i].y - 4.f), SCREEN_H - 1.f); } // the panel counts 1920x1088 from the top left; the picture starts two rows down
  static SceTouchPanelInfo back; static bool known = sceTouchGetPanelInfo(SCE_TOUCH_PORT_BACK, &back) >= 0 && back.maxAaX > back.minAaX && back.maxAaY > back.minAaY; SceTouchData r{}; if (opt(O_REAR) && known && sceTouchPeek(SCE_TOUCH_PORT_BACK, &r, 1) >= 0 && r.reportNum == 1) { s.rear = true; s.bx = (r.report[0].x - back.minAaX) * (float)SCREEN_W / (back.maxAaX - back.minAaX); s.by = SCREEN_H - (r.report[0].y - back.minAaY) * (float)SCREEN_H / (back.maxAaY - back.minAaY); } // one finger; two are the hands that hold the console
  if (s.buttons || s.touches || s.lx || s.ly || s.rx || s.ry) lastInput = real_now(); return s; }

// ---- the start picture instead of vitaGL's logo, until the first shaders are ready; copied straight to the screen's memory
static uint32_t* bootPix; static void boot_load() { png_image im; memset(&im, 0, sizeof im); im.version = PNG_IMAGE_VERSION; if (!png_image_begin_read_from_file(&im, "app0:tailor/boot.png")) { LOG("no start picture: %s", im.message); return; } if (im.width != 960 || im.height != 544) { png_image_free(&im); return; } im.format = PNG_FORMAT_RGBA; bootPix = (uint32_t*)malloc(960 * 544 * 4); if (!png_image_finish_read(&im, nullptr, bootPix, 0, nullptr)) { LOG("start picture: %s", im.message); free(bootPix); bootPix = nullptr; } }
static GLboolean boot_begin(const vglSplashDetails*) { return GL_TRUE; } static GLboolean boot_end(const vglSplashDetails*) { free(bootPix); bootPix = nullptr; return GL_TRUE; }
static GLboolean boot_draw(const vglSplashDetails*) { static void* done[3]; SceDisplayFrameBuf f{}; f.size = sizeof f; if (!bootPix || sceDisplayGetFrameBuf(&f, SCE_DISPLAY_SETBUF_NEXTFRAME) < 0 || !f.base || f.pitch < 960) return GL_TRUE; for (void*& d : done) { if (d == f.base) return GL_TRUE; if (d) continue; d = f.base; for (int y = 0; y < 544; y++) memcpy((uint32_t*)f.base + y * f.pitch, bootPix + y * 960, 960 * 4); break; } return GL_TRUE; } // once per screen buffer

// All files must be there in full size: copying some 300 MB to a memory card can stop halfway. files.txt is the converter's list of them.
static void check_files() {
  std::string bad; int n = 0; auto look = [&](const std::string& name, long long size) { SceIoStat st; if (sceIoGetstat((dataDir + "/" + name).c_str(), &st) >= 0 && (size < 0 || (long long)st.st_size == size)) return; if (n++ < 5) bad += (bad.empty() ? "" : ", ") + name; };
  if (FILE* f = fopen((dataDir + "/files.txt").c_str(), "r")) { char b[200]; while (fgets(b, sizeof b, f)) { char* e; long long z = strtoll(b, &e, 10); std::string name = *e == ' ' ? e + 1 : ""; while (!name.empty() && (unsigned char)name.back() <= ' ') name.pop_back(); if (!name.empty()) look(name, z); } fclose(f); }
  else for (const char* name : {"objects.pack", "sounds.pack"}) look(name, -1);
  if (n) message("The game's data is incomplete", "Missing or cut short in " + dataDir + ":\n" + bad + (n > 5 ? " and " + std::to_string(n - 5) + " more" : "") + "\nPlease copy the folder made by the converter again, completely."); }

// The screen shows a picture every 1/59.94 s, but the turns of the main loop come some milliseconds early or late, because the graphics chip works behind. With the measured time as the step everything that moves would tremble. So a picture counts for exactly as long as it is shown; when the clock is a whole picture ahead, the next step is one longer.
static float even_step(double real) {
  static float rate; if (rate < 50) { if (sceDisplayGetRefreshRate(&rate) < 0 || rate < 50 || rate > 70) rate = 59.94f; } double step = (g_fpsCap == 30 ? 2 : 1) / (double)rate; static double owed; owed += std::min(real, .25) - step; double dt = step; while (owed > 1.5 * step) { owed -= step; dt += step; } owed = std::max(owed, -step); return (float)dt; }

int main() {
  int stack; sceIoMkdir("ux0:data", 0777); SceAppUtilInitParam ip; SceAppUtilBootParam bp; memset(&ip, 0, sizeof ip); memset(&bp, 0, sizeof bp); sceAppUtilInit(&ip, &bp); SceCommonDialogConfigParam dp; sceCommonDialogConfigParamInit(&dp); dp.language = (SceSystemParamLang)param(SCE_SYSTEM_PARAM_ID_LANG, SCE_SYSTEM_PARAM_LANG_ENGLISH_US); dp.enterButtonAssign = (SceSystemParamEnterButtonAssign)param(SCE_SYSTEM_PARAM_ID_ENTER_BUTTON, SCE_SYSTEM_PARAM_ENTER_BUTTON_CROSS); sceCommonDialogSetConfigParam(&dp); swapped = param(SCE_SYSTEM_PARAM_ID_ENTER_BUTTON, SCE_SYSTEM_PARAM_ENTER_BUTTON_CROSS) == SCE_SYSTEM_PARAM_ENTER_BUTTON_CIRCLE;
  for (const char* d : {"ux0:data/ntraholic", "uma0:data/ntraholic", "imc0:data/ntraholic", "xmc0:data/ntraholic", "grw0:data/ntraholic", "ur0:data/ntraholic"}) if (there(std::string(d) + "/textures.pack")) { dataDir = d; break; } bool data = !dataDir.empty(); if (!data) { dataDir = "ux0:data/ntraholic"; sceIoMkdir(dataDir.c_str(), 0777); } sceIoMkdir(persistent_dir().c_str(), 0777);
  std::string lf = dataDir + "/log.txt", lo = dataDir + "/log_before.txt"; sceIoRemove(lo.c_str()); sceIoRename(lf.c_str(), lo.c_str()); log_open(lf); LOG("Ntraholic for PS Vita, build " __DATE__ " " __TIME__ ", data in %s", dataDir.c_str());
  scePowerSetArmClockFrequency(444); scePowerSetBusClockFrequency(222); scePowerSetGpuClockFrequency(222); scePowerSetGpuXbarClockFrequency(166); sceCtrlSetSamplingMode(SCE_CTRL_MODE_ANALOG); sceTouchSetSamplingState(SCE_TOUCH_PORT_FRONT, SCE_TOUCH_SAMPLING_STATE_START); sceTouchSetSamplingState(SCE_TOUCH_PORT_BACK, SCE_TOUCH_SAMPLING_STATE_START); ui_swapped = swapped;
  if (!data) message("The game's data is missing", "This app needs the converted data of your own copy of the game. Run the converter on your PC and copy the folder it makes to\nux0:data/ntraholic\nso that ux0:data/ntraholic/textures.pack exists. The README explains the steps."); check_files();
  if (!there("ur0:data/libshacccg.suprx") && !there("ur0:data/external/libshacccg.suprx")) message("libshacccg.suprx is missing", "The game's graphics need the console's shader compiler, ur0:data/libshacccg.suprx. The homebrew app \"ShaRKBR33D\" installs it; after that this app starts.");
  g_fontDir = "app0:fonts"; rt_init(&stack, MANAGED_HEAP); LOG("managed heap ready");
  SceCtrlData held{}; sceCtrlPeekBufferPositive(0, &held, 1); if (held.buttons & SCE_CTRL_LTRIGGER) opt_set(O_SAFE, 1); g_texPlain = opt(O_SAFE); if (g_texPlain) LOG("compatible pictures: smaller and without palettes"); // L held at the start: in case the menus can't be seen
  boot_load(); data_open(dataDir); tailor_open("app0:tailor", swapped); if (!pack_open(dataDir + "/textures.pack") || !objects_packed()) message("The game's data doesn't fit this version", "The files in " + dataDir + " were made by an older converter, or they are damaged. Please make them again with the converter that came with this version and copy all of them to the console."); ahead_open("app0:tailor/order.bin"); letters_open("app0:tailor/letters.bin"); // before the graphics start, because vitaGL takes all memory that is left; the packs are read in the background from now on
  vglSetupCustomSplashscreen(boot_begin, boot_end, boot_draw, GL_FALSE); vglSetCustomSplashscreenHashColor(0, 0, 0, 0); vglSetCircularPoolSize(6 << 20); vglUseTripleBuffering(GL_FALSE); vglSetupRenderTargetScenesNum(1, 4); vglSetupGarbageCollector(0x10000100 + 4, SCE_KERNEL_CPU_MASK_USER_1); if (vglInitExtended(0, 960, 544, 24 << 20, SCE_GXM_MULTISAMPLE_NONE)) LOG("vitaGL chose another screen size"); glOn = true; vglWaitVblankStart(GL_TRUE);
  LOG("vitaGL ready: video memory %u KB, memory %u KB, contiguous %u KB free", (unsigned)(vglMemFree(VGL_MEM_VRAM) >> 10), (unsigned)(vglMemFree(VGL_MEM_RAM) >> 10), (unsigned)(vglMemFree(VGL_MEM_PHYCONT) >> 10)); g_texBudget = 84u << 20; // the budget counts only without the port's own division of the picture memory
  if (!g_texPlain) { size_t all = 0; auto area = [&](vglMemType t, size_t leave, size_t most) { size_t n = vglMemFree(t); n = n > leave ? std::min(n - leave, most) & ~(size_t)0xFFFF : 0; void* p = n ? vglAlloc(n, t) : nullptr; if (p) { tex_area(p, n); all += n; } }; area(VGL_MEM_VRAM, 16 << 20, 86 << 20); area(VGL_MEM_PHYCONT, 64 << 10, 26 << 20); LOG("%u KB for pictures", (unsigned)(all >> 10)); }
  bool snd = sounds_open(dataDir + "/sounds.pack"); double t0 = real_now(); render_init(0, 2, 960, 540); LOG("shaders ready after %.1f s", real_now() - t0); loop_init(); UnityEngine_Random_InitState((int32_t)sceKernelGetProcessTimeLow() ^ (int32_t)time(nullptr));
  if (snd) { freeB = new Sem; fullB = new Sem; for (int i = 0; i < BLOCKS; i++) freeB->post(); sys_thread(mixer, T_AUDIO); sys_thread(speaker, T_AUDIO); }
  if (opt(O_VITA)) trophies_start(); scene_request(0); double last = real_now(), rep = last, sum = 0, worst = 0; int n = 0, late = 0; lastInput = last;
  SceRtcTick clock{}; sceRtcGetCurrentTick(&clock); int place = g_sceneNo; double due = last;
  double lastPic = real_now(); int lastV = sceDisplayGetVcount(); while (!g_quit) { double now = real_now(); float dt = even_step(now - last); last = now; SceRtcTick c{}; sceRtcGetCurrentTick(&c); double gone = (c.tick - clock.tick) * 1e-6; clock = c; if (gone > 3 && place == g_sceneNo && scene_pending() < 0) app_woke(gone); /* the clock ran on while this program stood still */ place = g_sceneNo; PadState s = controls(); { static bool held; held |= window; if (held && !window && !s.buttons && !s.touches) held = false; if (held) s = PadState{}; } /* the console's own window has the buttons; one that closed it does nothing more */ double a = real_now(); app_frame(s, dt); double busy = real_now() - a - waited; waited = 0; if (g_fpsCap == 30) { due = std::max(due + 1 / 30., real_now() - 1 / 30.); while (due - real_now() > .009) sceDisplayWaitVblankStart(); } else due = real_now(); { int v = sceDisplayGetVcount(); app_pace(now - lastPic, busy, v - lastV); lastPic = now; lastV = v; } sum += busy; worst = std::max(worst, busy); late += busy > 1 / 60.; n++; if (now - lastInput < 600) sceKernelPowerTick(SCE_KERNEL_POWER_TICK_DEFAULT);
    if (now - rep > 10) { extern double g_texWait; extern int g_texWaits; extern size_t g_cardReads; extern std::atomic<size_t> g_texCard, g_texOut, g_texBusy; struct mallinfo m = mallinfo(); LOG("[speed] %s: %.1f pictures/s, %.1f ms of work on average, %.0f ms at most, %d over 16 ms; waited %d times for a picture, %.0f ms; unpacked %.1f MB of pictures in %.0f ms; from the card: %u pictures, %u pieces of objects; %d draws, %d triangles; memory: C++ %d of %d KB, C# %u KB, pictures %u KB, vitaGL free %u + %u KB", scene_name().c_str(), n / (now - rep), sum / n * 1000, worst * 1000, late, g_texWaits, g_texWait * 1000, (double)g_texOut / 1048576, (double)g_texBusy / 1000, (unsigned)g_texCard, (unsigned)g_cardReads, g_drawCalls, g_tris, (int)(m.uordblks >> 10), (int)(m.arena >> 10), (unsigned)(gc_used_blocks() * 64), (unsigned)(tex_bytes() >> 10), (unsigned)(vglMemFree(VGL_MEM_VRAM) >> 10), (unsigned)(vglMemFree(VGL_MEM_RAM) >> 10)); rep = now; sum = worst = 0; n = late = 0; g_texWait = g_texWaits = 0; g_texCard = 0; g_texOut = 0; g_texBusy = 0; g_cardReads = 0; } }
  LOG("the game was closed from its menu"); soundOff = true; disk_rest(); sceKernelDelayThread(100000); log_close(); sceKernelExitProcess(0); }
