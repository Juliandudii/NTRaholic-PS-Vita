// The console's own trophies. The pack in the VPK comes from art/make_trophies.py; a Vita takes such a pack from homebrew only with
// the plugin NoTrpDrm. Without it the console says no at the third step, and from then on nothing in here does anything: the game's
// own cabinet on the phone needs none of this. A thread does all the asking, because the console can take a while for an answer.
// Only the window with which the console sets the pack up at the first start belongs to the main thread: gfx_swap shows it.
#include <psp2/common_dialog.h>
#include <psp2/kernel/clib.h>
#include <psp2/kernel/threadmgr.h>
#include <psp2/np/common.h>
#include <psp2/sysmodule.h>
#include <atomic>
#include "app.h"
#include "sys.h"
struct SetupParam { int sdk; SceCommonDialogParam common; int context, options; uint8_t rest[128]; };
struct SetupResult { int result; uint8_t rest[252]; };
extern "C" {
int sceNpTrophyInit(void* pool); int sceNpTrophyCreateContext(int* ctx, const SceNpCommunicationId* id, const SceNpCommunicationSignature* sign, uint64_t options); int sceNpTrophyCreateHandle(int* h); int sceNpTrophyDestroyHandle(int h);
int sceNpTrophyUnlockTrophy(int ctx, int h, int id, int* platinum); int sceNpTrophyGetTrophyUnlockState(int ctx, int h, uint32_t flags[4], uint32_t* count);
int sceNpTrophySetupDialogInit(const SetupParam* p); int sceNpTrophySetupDialogGetStatus(); int sceNpTrophySetupDialogGetResult(SetupResult* r); int sceNpTrophySetupDialogTerm(); }

enum { REST, ASKS, READY, SHOWS, SHOWN, OPEN, SHUT }; static std::atomic<int> at{REST}; static std::atomic<uint64_t> want{0}, has{0}; static int ctx = -1; static Sem* wake;
static void shut(const char* step, int code) { LOG("[trophies] the console keeps its cabinet closed (%s: %08x); that is normal without the plugin NoTrpDrm", step, code); at = SHUT; }

static int work(SceSize, void*) {
  static SceNpCommunicationId id = {{'N', 'T', 'R', 'A', '0', '0', '0', '0', '1'}, 0, 0, 0}; static SceNpCommunicationSignature sign = {{0xb9, 0xdd, 0xe1, 0x3b, 1}}; // empty but for its head: the plugin's job
  int r = sceSysmoduleLoadModule(SCE_SYSMODULE_NP_TROPHY); if (r < 0) { shut("its module", r); return sceKernelExitDeleteThread(0); } r = sceNpTrophyInit(nullptr); if (r < 0) { shut("its start", r); return sceKernelExitDeleteThread(0); }
  r = sceNpTrophyCreateContext(&ctx, &id, &sign, 0); if (r < 0) { shut("the pack", r); return sceKernelExitDeleteThread(0); } at = READY; wake->wait(); if (at == SHUT) return sceKernelExitDeleteThread(0);
  int h = -1; uint32_t flags[4] = {}, n = 0; r = sceNpTrophyCreateHandle(&h); if (r >= 0) { r = sceNpTrophyGetTrophyUnlockState(ctx, h, flags, &n); sceNpTrophyDestroyHandle(h); } if (r < 0) { shut("what is in it", r); return sceKernelExitDeleteThread(0); }
  has = flags[0] | (uint64_t)flags[1] << 32; at = OPEN; LOG("[trophies] the console's cabinet is open, %d of %u won", __builtin_popcountll(has), n);
  for (;; wake->wait()) while (const uint64_t m = want & ~has) { const int i = __builtin_ctzll(m); int platinum = -1; h = -1; r = sceNpTrophyCreateHandle(&h); if (r >= 0) { r = sceNpTrophyUnlockTrophy(ctx, h, i, &platinum); sceNpTrophyDestroyHandle(h); } LOG("[trophies] %d: %08x%s", i, r, platinum >= 0 ? ", and with it platinum" : ""); has |= 1ull << i; } } // one that the console refuses is asked for again at the next start

void trophies_start() { if (at != REST || num_get("vita_refused", 0)) return; at = ASKS; wake = new Sem; const SceUID t = sceKernelCreateThread("trophies", work, 0x10000100 + 6, 64 << 10, 0, SCE_KERNEL_CPU_MASK_USER_1, nullptr); if (t < 0 || sceKernelStartThread(t, 0, nullptr) < 0) shut("a thread", t); }
bool trophies_window() { // true: the console's window is part of the next picture
  if (at == READY) { static SetupParam p; sceClibMemset(&p, 0, sizeof p); _sceCommonDialogSetMagicNumber(&p.common); p.sdk = PSP2_SDK_VERSION; p.context = ctx; const int r = sceNpTrophySetupDialogInit(&p); if (r < 0) { shut("its window", r); wake->post(); } else at = SHOWS; }
  if (at != SHOWS) return false; if (sceNpTrophySetupDialogGetStatus() == SCE_COMMON_DIALOG_STATUS_RUNNING) return true;
  static SetupResult q; const int r = sceNpTrophySetupDialogGetResult(&q); sceNpTrophySetupDialogTerm(); if (r < 0 || q.result) { LOG("[trophies] the setup window: %08x, %08x", r, q.result); num_set("vita_refused", 1); /* no such window at every start: only after the switch in the settings was off once */ } at = SHOWN; wake->post(); return false; }

int sys_trophies(uint64_t won) { want = won; trophies_start(); if (at == OPEN && (want & ~has)) wake->post(); return at == OPEN ? 2 : at == SHUT || at == REST ? 0 : 1; }
