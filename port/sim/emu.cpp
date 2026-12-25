// Test tool: the console program inside an emulator such as Vita3K, on a computer without Sony's shader compiler. The program, vitaGL and everything the emulator
// answers for (memory, threads, files, sound, controls, clock, trophies) are the real thing; only the graphics chip and the shader compiler are the stand-ins of simgxm.cpp.
// ux0:data/ntraholic/test.txt says what to do: the commands of simbot.cpp, one in a line, and before them settings:
//   shots <ticks>   these pictures are really drawn, saved as ux0:data/ntraholic/shot-<tick>.ppm and left on the screen for a while
//   hold <seconds>  how long     ticks <n>  the end     seed <n>     paint <n>  so many pictures before each of them are drawn as well (8)
#include <psp2/ctrl.h>
#include <psp2/io/fcntl.h>
#include <psp2/io/stat.h>
#include <psp2/kernel/processmgr.h>
#include <psp2/kernel/sysmem.h>
#include <psp2/kernel/threadmgr.h>
#include <psp2/touch.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <string>
#include "engine.h"
void UnityEngine_Random_InitState(int32_t); void stand_drop();
extern "C" {
void sim_bot(int tick, const char* setup); int __real_sceCtrlPeekBufferPositive(int port, SceCtrlData* c, int n); int __real_sceTouchPeek(SceUInt32 port, SceTouchData* t, SceUInt32 n); int __real_sceKernelGetFreeMemorySize(SceKernelFreeMemorySizeInfo* i);
const char* sim_shots; int sim_early, sim_badshader, sim_pix, sim_paint = 8; }
static int tick, end_, seed; static float hold = 3; static std::string shots, script; static SceUID first; static unsigned keys, extra; static struct { int on, x, y; } front, rear; static int stick[4] = {128, 128, 128, 128}; static long drawn, pictures;

extern "C" {
void sim_say(const char* f, int a, int b, int c, int d) { char t[400]; snprintf(t, sizeof t, f, a, b, c, d); LOG("[chip] %s", t); }
int sim_bad(const char* w, int c) { LOG("REFUSED: %s", w); return c; }
int sim_tick() { return tick; } int sim_main_thread() { return sceKernelGetThreadId() == first; } void sim_num(int) {} void sim_frame(int n) { drawn += n; pictures++; }
static char* pool; static unsigned left; // taken before vitaGL takes all the rest
void* sim_map(unsigned n) { n = (n + 4095) & ~4095u; if (n <= left) { void* p = pool; pool += n; left -= n; return p; } void* p = nullptr; SceUID id = sceKernelAllocMemBlock("test tool", SCE_KERNEL_MEMBLOCK_TYPE_USER_RW, n, nullptr); if (id < 0 || sceKernelGetMemBlockBase(id, &p) < 0) { LOG("REFUSED: %u KB for the test tool: %08x", n >> 10, id); return nullptr; } memset(p, 0, n); return p; }
int sim_block(unsigned a, unsigned* base, unsigned* n) { SceKernelMemBlockInfo i; memset(&i, 0, sizeof i); i.size = sizeof i; int r = sceKernelGetMemBlockInfoByAddr((void*)a, &i); if (r < 0) { LOG("memory block at %08x: %08x", a, r); return 0; } *base = (unsigned)i.mappedBase; *n = i.mappedSize; return 1; }
int sim_there(const char* f) { SceIoStat s; return sceIoGetstat(f, &s) >= 0; }
void sim_picture(int t, const void* p, unsigned pitch) { char n[80]; snprintf(n, sizeof n, "ux0:data/ntraholic/shot-%d.ppm", t); SceUID f = sceIoOpen(n, SCE_O_WRONLY | SCE_O_CREAT | SCE_O_TRUNC, 0777); if (f < 0) { LOG("no picture file: %08x", f); return; } sceIoWrite(f, "P6 960 544 255\n", 15); static uint8_t row[960 * 3]; for (int y = 0; y < 544; y++) { const uint8_t* q = (const uint8_t*)p + y * pitch * 4; for (int x = 0; x < 960; x++) memcpy(row + x * 3, q + x * 4, 3); sceIoWrite(f, row, sizeof row); } sceIoClose(f); }
void sim_shown(int t) { LOG("[shown] %d", t); sceKernelDelayThread((SceUInt)(hold * 1e6f)); }
// what the test robot does with its fingers
void sim_touch(int on, int x, int y, int square) { front = {on, x, y}; extra = square ? SCE_CTRL_SQUARE : 0; } void sim_back(int on, int x, int y) { rear = {on, x, y}; } void sim_press(unsigned b) { keys = b; } void sim_stick(int right, int x, int y) { stick[right * 2] = x; stick[right * 2 + 1] = y; } void sim_tilt(float, float) {}

static void setup() {
  first = sceKernelGetThreadId(); pool = (char*)sim_map(40 << 20); left = pool ? 40 << 20 : 0; SceUID f = sceIoOpen("ux0:data/ntraholic/test.txt", SCE_O_RDONLY, 0); if (f < 0) return; std::string all; char b[512]; for (int n; (n = sceIoRead(f, b, sizeof b)) > 0;) all.append(b, n); sceIoClose(f);
  for (size_t i = 0; i < all.size();) { size_t e = all.find('\n', i); if (e == std::string::npos) e = all.size(); std::string l = all.substr(i, e - i); i = e + 1; while (!l.empty() && (unsigned char)l.back() <= ' ') l.pop_back(); if (l.empty() || l[0] == '#') continue; size_t g = l.find(' '); std::string a = l.substr(0, g), v = g == std::string::npos ? "" : l.substr(g + 1);
    if (a == "shots") shots = v; else if (a == "hold") hold = (float)atof(v.c_str()); else if (a == "ticks") end_ = atoi(v.c_str()); else if (a == "seed") seed = atoi(v.c_str()); else if (a == "paint") sim_paint = atoi(v.c_str()); else if (a[0] >= '0' && a[0] <= '9') script += l + ";"; else LOG("[error] test.txt: %s", l.c_str()); }
  sim_shots = shots.c_str(); }
static bool shot_in(int t) { for (const char* p = sim_shots; p && *p;) { char* e; if (strtol(p, &e, 10) == t) return true; p = *e ? e + 1 : e; } return false; }

int __wrap_sceCtrlPeekBufferPositive(int port, SceCtrlData* c, int n) {
  int r = __real_sceCtrlPeekBufferPositive(port, c, n); if (!tick++) setup(); if (r < 0) LOG("[error] the buttons: %08x", r); if (tick == 1 && seed) UnityEngine_Random_InitState(seed);
  if (end_ && tick >= end_) { LOG("end of the test: %ld pictures, %ld drawings", pictures, drawn); sceKernelDelayThread(300000); sceKernelExitProcess(0); }
  if (!script.empty()) { if (tick == 1) sim_bot(0, script.c_str()); if (end_ && tick == end_ - 1) sim_bot(-1, nullptr); if (tick > 5) sim_bot(tick, nullptr); } if (sim_paint > 0 && shot_in(tick + sim_paint)) stand_drop();
  c->buttons |= keys | extra; uint8_t* s[] = {&c->lx, &c->ly, &c->rx, &c->ry}; for (int i = 0; i < 4; i++) if (stick[i] != 128) *s[i] = (uint8_t)stick[i]; return r; }
int __wrap_sceTouchPeek(SceUInt32 port, SceTouchData* t, SceUInt32 n) { int r = __real_sceTouchPeek(port, t, n); static int told[2]; if (r < 0 && told[port & 1]++ < 3) LOG("[error] the touch panel %u: %08x", (unsigned)port, r); auto& w = port == SCE_TOUCH_PORT_FRONT ? front : rear; if (w.on) { SceUInt64 at = r > 0 ? t->timeStamp : sceKernelGetProcessTimeWide(); memset(t, 0, sizeof *t); t->timeStamp = at; t->reportNum = 1; t->report[0].x = (short)w.x; t->report[0].y = (short)w.y; return 1; } return r; }
int __wrap_sceKernelGetFreeMemorySize(SceKernelFreeMemorySizeInfo* i) { int r = __real_sceKernelGetFreeMemorySize(i); static int n; if (n++ < 6) LOG("[memory] the emulator says %08x: %d + %d + %d KB", r, i->size_user >> 10, i->size_cdram >> 10, i->size_phycont >> 10); return r; }
}
