#include "life.h"
#define STUB(n) void n(float in) { app_screen(in, K_NAVY, K_NAVY); app_end(); if (app_home(in, K_WHITE)) page_close(); }
STUB(page_tasks) STUB(page_trophies) STUB(page_bank) STUB(page_garage) STUB(page_arcade) STUB(page_capsule) STUB(page_lucky) STUB(page_music)
int bank_news() { return 0; } int capsule_news() { return 0; } int lucky_news() { return 0; }
