exec(open('/tmp/claude-0/s/686048721286/scratchpad/rep.py').read())
D='/home/user/ntraholic-vita-port/port/engine/'
edit(D+'pad.cpp',[('#include "home.h"\n','#include "skin.h"\n')])
edit(D+'walk.cpp',[('#include "home.h"\n','#include "skin.h"\n')])
edit(D+'photo.cpp',[('#include "home.h"\n','#include "skin.h"\n'),
 ('ui_disc(72, 70, 23, fade(blend(C_INK, C_PINK, b.held ? 1.f : 0.f), .85f)); ui_icon(I_BACK, 72, 70, 24, C_PAPER);','ui_disc(72, 70, 24, ink(0, .7f)); ui_ring({48, 46, 48, 48}, 24, 2, fade(C_PAPER, .85f)); ui_icon(I_BACK, 72, 70, 24, b.held ? K_CYAN : C_PAPER);'),
 ('ui_disc(898, 270, 36, fade(C_INK, .55f));','ui_disc(898, 270, 36, ink(0, .5f));'),
 ('g.held ? C_PINK : fade(C_PAPER, busy ? .4f : 1.f));','g.held ? K_CYAN : fade(C_PAPER, busy ? .4f : 1.f));'),
 ('ui_arc(898, 270, 34.5f, 3, t, t + .3f, C_PINK);','ui_arc(898, 270, 34.5f, 3, t, t + .3f, K_CYAN);'),
 ('ui_round({480 - w / 2 - 18, 474, w + 36, 38}, 10, fade(C_INK, .85f * k)); ui_text(UF_TEXT, 17, 480, 499, h, fade(C_PAPER, k), MID);','sk_box({480 - w / 2 - 18, 474, w + 36, 38}, K_WHITE, K_NAVY, k, 6, 1.6f, .85f); ui_text(UF_TEXT, 17, 480, 499, h, fade(K_WHITE, k), MID);')])
